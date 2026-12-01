#!/usr/bin/env python3
"""
bottle_orbit.py (v3) - PiDog encuentra una botella VERDE y la rodea
sin detenerse, con la cabeza siempre apuntando a la botella.

Tres partes trabajan al mismo tiempo:
  * CAMARA  : captura y detecta sin parar. Si la camara falla o se cierra,
              se vuelve a abrir sola.
  * CABEZA  : gira (izq/der) y sube/baja para mantener la botella centrada.
              Si la pierde, la busca moviendo la cabeza.
  * PATAS   : deciden el siguiente paso usando hacia donde apunta la cabeza:
              BUSCAR -> ACERCARSE -> RODEAR (la botella queda a su izquierda).

No usa el sensor ultrasonico (el tuyo lee -2 cm).

Uso (en la Pi, dentro de ~/pidog/examples):
  sudo python3 -B -u bottle_orbit.py --sample       # mide el color de TU botella
  sudo python3 -B -u bottle_orbit.py --calibrate    # solo camara, sin motores
  sudo python3 -B -u bottle_orbit.py --test-head    # hacia donde gira la cabeza
  sudo python3 -B -u bottle_orbit.py --track-only   # la cabeza sigue la botella, patas quietas
  sudo python3 -B -u bottle_orbit.py --spin-test    # calibra giros + giroscopio (una vez)
  sudo python3 -B -u bottle_orbit.py                # mision completa
  Ctrl+C para detener.
"""
import argparse
import bisect
import json
import os
import sys
import threading
import time
from collections import deque

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))   # con sudo, ~ seria /root
SNAP_DIR = os.path.join(HERE, "bottle_snaps")
CALIB_FILE = os.path.join(HERE, "bottle_orbit_calib.json")
_t0 = time.time()


def log(msg):
    print(f"[{time.time() - _t0:7.2f}s] {msg}", flush=True)


# ============================================================================
# Vision
# ============================================================================
class Detection:
    def __init__(self, cx, cy, w, h, area, frame_w, frame_h, box):
        self.cx, self.cy, self.w, self.h, self.area = cx, cy, w, h, area
        self.frame_w, self.frame_h, self.box = frame_w, frame_h, box

    @property
    def ex(self):  # -1 borde izq, 0 centro, +1 borde der
        return (self.cx - self.frame_w / 2) / (self.frame_w / 2)

    @property
    def ey(self):  # -1 arriba, 0 centro, +1 abajo
        return (self.cy - self.frame_h / 2) / (self.frame_h / 2)

    @property
    def size(self):  # altura de la botella / altura de la imagen
        return self.h / self.frame_h

    def __repr__(self):
        return f"<x={self.ex:+.2f} y={self.ey:+.2f} tam={self.size:.2f}>"


def _tall_part(mask, x, y, w, h):
    """Si la botella se junta con algo verde y plano (tapete, mesa), quedarse
    con la columna alta de la mancha."""
    roi = mask[y:y + h, x:x + w] > 0
    cols = roi.sum(axis=0)
    peak = int(cols.max())
    if peak < 8:
        return None
    tall = cols >= 0.6 * peak
    i = int(np.argmax(cols))
    a = i
    while a > 0 and tall[a - 1]:
        a -= 1
    b = i
    while b < w - 1 and tall[b + 1]:
        b += 1
    sub = roi[:, a:b + 1]
    rows = np.where(sub.any(axis=1))[0]
    if len(rows) == 0 or b - a + 1 >= w * 0.9:
        return None
    y0, y1 = int(rows[0]), int(rows[-1])
    return (x + a, y + y0, b - a + 1, y1 - y0 + 1, float(sub.sum()))


def detect_green_bottle(bgr, args, prev=None):
    """prev = deteccion anterior reciente (para preferir el mismo objeto)."""
    h_img, w_img = bgr.shape[:2]
    blur = cv2.GaussianBlur(bgr, (5, 5), 0)
    hsv = cv2.cvtColor(blur, cv2.COLOR_BGR2HSV)
    low, high = list(args.hsv_low), list(args.hsv_high)
    mask = cv2.inRange(hsv, np.array(low, np.uint8), np.array(high, np.uint8))
    if cv2.countNonZero(mask) > args.auto_frac * w_img * h_img:
        # Demasiado "verde" (pared, piso o mesa verde): subir el umbral de
        # saturacion para quedarse solo con lo mas intenso (la botella).
        sat = hsv[:, :, 1][mask > 0]
        low[1] = int(min(240, np.percentile(sat, 70) + 25))
        mask = cv2.inRange(hsv, np.array(low, np.uint8), np.array(high, np.uint8))
    k = np.ones((3, 3), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k, iterations=1)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k, iterations=2)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    min_area = args.min_area_frac * w_img * h_img
    best, best_score = None, 0.0
    boxes = []
    for c in contours:
        area = cv2.contourArea(c)
        if area < min_area:
            continue
        x, y, w, h = cv2.boundingRect(c)
        boxes.append((x, y, w, h, area))
        # Si es ancha o "hueca", probar quedarse con la parte alta.
        if h / max(w, 1) < args.min_aspect or area / max(w * h, 1) < args.min_fill:
            part = _tall_part(mask, x, y, w, h)
            if part is not None:
                boxes.append(part)
    for x, y, w, h, area in boxes:
        if area < min_area or w > args.max_width_frac * w_img:
            continue   # muy chica, o tan ancha que es pared/mesa/tapete
        aspect = h / max(w, 1)
        # Una botella de pie es mas alta que ancha. Excepcion: si esta tan cerca
        # que toca arriba Y abajo de la imagen. (Un tapete en el piso solo toca abajo.)
        clipped_both = y <= 2 and y + h >= h_img - 2
        if aspect < args.min_aspect and not clipped_both:
            continue
        fill = cv2.countNonZero(mask[y:y + h, x:x + w]) / max(w * h, 1)
        if fill < args.min_fill:          # manchas de ruido: muy "huecas"
            continue
        # Lo de alrededor NO debe ser verde tambien (si lo es, es pared/mesa
        # verde y no una botella). Otros colores fuertes (rojo, azul) no importan.
        gap, pad = 3, max(6, w // 2)
        x0, y0 = max(0, x - gap - pad), max(0, y - gap - pad)
        x1, y1 = min(w_img, x + w + gap + pad), min(h_img, y + h + gap + pad)
        ring = mask[y0:y1, x0:x1]
        ring_sel = np.ones(ring.shape, bool)
        gx0, gy0 = max(0, x - gap - x0), max(0, y - gap - y0)
        ring_sel[gy0:y - y0 + h + gap, gx0:x - x0 + w + gap] = False
        if ring_sel.any() and (ring[ring_sel] > 0).mean() > args.max_ring_green:
            continue
        score = area * (0.5 + fill) * min(aspect, 3.0)
        if prev is not None:
            ex = (x + w / 2 - w_img / 2) / (w_img / 2)
            if abs(ex - prev.ex) < 0.35 and 0.5 < (h / h_img) / max(prev.size, 1e-3) < 2.0:
                score *= 4.0   # fijacion: seguir el mismo objeto
        if score > best_score:
            best_score = score
            best = Detection(x + w / 2, y + h / 2, w, h, area, w_img, h_img, (x, y, w, h))
    return best, mask


class Confirmer:
    """Solo acepta una botella NUEVA si aparece en 2 cuadros seguidos en el mismo lugar."""

    def __init__(self, need=2, forget=0.5):
        self.need, self.forget = need, forget
        self.count, self.last, self.tracking, self.last_t = 0, None, False, -1e9

    def update(self, det, t):
        if det is None:
            if t - self.last_t > self.forget:   # la perdimos de verdad
                self.count, self.last, self.tracking = 0, None, False
            return None
        self.last_t = t
        if self.last is not None and abs(det.ex - self.last.ex) < 0.5:
            self.count += 1
        else:
            self.count = 1
        self.last = det
        if self.tracking or self.count >= self.need:
            self.tracking = True
            return det
        return None


def annotate(img, det):
    out = img.copy()
    if det is not None:
        x, y, w, h = det.box
        cv2.rectangle(out, (x, y), (x + w, y + h), (0, 0, 255), 2)
        cv2.putText(out, f"x={det.ex:+.2f} tam={det.size:.2f}", (x, max(12, y - 4)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
    cv2.line(out, (out.shape[1] // 2, 0), (out.shape[1] // 2, out.shape[0]), (255, 255, 255), 1)
    return out


# ============================================================================
# Camara continua con reconexion automatica
# ============================================================================
def open_picamera(args):
    from picamera2 import Picamera2
    cam = Picamera2()
    cfg = cam.create_video_configuration(
        main={"size": (args.width, args.height), "format": "RGB888"},
        buffer_count=4)
    cam.configure(cfg)
    cam.start()
    time.sleep(1.0)
    return cam


class CameraWorker(threading.Thread):
    """Captura y detecta en un hilo propio. Nunca se cierra mientras corre."""

    def __init__(self, args, opener=open_picamera):
        super().__init__(daemon=True)
        self.args, self.opener = args, opener
        self.lock = threading.Lock()
        self.running = True
        self.det, self.det_time, self.frame_id = None, 0.0, 0
        self.last_frame_time = 0.0
        self.img = None
        self.reconnects = 0
        self.fps = 0.0
        self.confirm = Confirmer()

    def latest(self):
        with self.lock:
            return self.det, self.det_time, self.frame_id

    def latest_image(self):
        with self.lock:
            return None if self.img is None else self.img.copy(), self.det

    def stop(self):
        self.running = False

    def _grab(self, cam):
        try:
            return cam.capture_array("main", wait=2.0)
        except TypeError:  # versiones viejas de picamera2
            return cam.capture_array("main")

    def _fix(self, img):
        a = self.args
        if img.ndim == 3 and img.shape[2] == 4:
            img = img[:, :, :3]
        if a.swap_rb:
            img = img[:, :, ::-1]
        if a.flip:
            img = cv2.flip(img, -1)
        if a.mirror:
            img = cv2.flip(img, 1)
        return np.ascontiguousarray(img)

    @staticmethod
    def _close(cam):
        for fn in ("stop", "close"):
            try:
                getattr(cam, fn)()
            except Exception:
                pass

    def run(self):
        cam, fails, n, t_fps = None, 0, 0, time.time()
        snap_i = 0
        while self.running:
            if cam is None:
                try:
                    cam = self.opener(self.args)
                    if fails or self.reconnects:
                        log("[CAMARA] abierta de nuevo")
                    fails = 0
                except Exception as e:
                    fails += 1
                    log(f"[CAMARA] no abre ({e}); reintento {fails}")
                    if fails == 3:
                        log("[CAMARA] Pista: ?hay otro programa usando la camara? "
                            "(buddy_ultra.py, vilib, otra terminal). Cierralo.")
                    time.sleep(min(3.0, 0.5 * fails))
                    continue
            try:
                t_cap = time.time()
                img = self._fix(self._grab(cam))
            except Exception as e:
                self.reconnects += 1
                log(f"[CAMARA] se cayo ({type(e).__name__}: {e}); reconectando...")
                self._close(cam)
                cam = None
                time.sleep(0.3)
                continue
            small = cv2.resize(img, (self.args.proc_width, int(img.shape[0] * self.args.proc_width / img.shape[1])))
            with self.lock:
                prev = self.det if t_cap - self.det_time < 0.5 else None
            det, _ = detect_green_bottle(small, self.args, prev)
            det = self.confirm.update(det, t_cap)
            with self.lock:
                self.frame_id += 1
                self.last_frame_time = t_cap
                self.img = small
                if det is not None:
                    self.det, self.det_time = det, t_cap
            n += 1
            if time.time() - t_fps >= 2.0:
                self.fps = n / (time.time() - t_fps)
                n, t_fps = 0, time.time()
            if self.args.save_every and self.frame_id % self.args.save_every == 0:
                snap_i += 1
                os.makedirs(SNAP_DIR, exist_ok=True)
                cv2.imwrite(os.path.join(SNAP_DIR, f"{snap_i:04d}.jpg"), annotate(small, det))
        if cam is not None:
            self._close(cam)


# ============================================================================
# Robot
# ============================================================================
class Robot:
    def __init__(self, args, dog=None):
        self.args = args
        if dog is None:
            from pidog import Pidog
            dog = Pidog()
        self.dog = dog
        self.head_lock = threading.Lock()

    # --- patas (sin bloquear) ---
    def queue(self, name, steps=1):
        self.dog.do_action(name, step_count=steps, speed=self.args.speed)

    def legs_busy(self):
        fn = getattr(self.dog, "is_legs_done", None)
        if callable(fn):
            return not fn()
        return len(getattr(self.dog, "legs_action_buffer", [])) > 0

    def do(self, name, steps=1):
        """Version que espera (solo para pararse/sentarse)."""
        self.queue(name, steps)
        self.dog.wait_all_done()

    # --- cabeza ---
    def head(self, yaw, pitch):
        """yaw > 0 = izquierda, pitch > 0 = arriba (corregido con --head-sign / --pitch-sign)."""
        a = self.args
        target = [[yaw * a.head_sign, 0, pitch * a.pitch_sign]]
        with self.head_lock:
            try:
                self.dog.head_move(target, immediately=True, speed=a.head_speed)
            except TypeError:
                self.dog.head_move(target, speed=a.head_speed)

    def leds(self, color, mode="breath"):
        try:
            self.dog.rgb_strip.set_mode(mode, color, bps=1.5)
        except Exception:
            pass

    def bark(self):
        try:
            self.dog.speak("single_bark_1", 80)
        except Exception:
            pass

    def close(self):
        try:
            self.head(0, 0)
            self.do("sit")
        except Exception:
            pass
        try:
            self.dog.close()
        except Exception:
            pass


# ============================================================================
# Giroscopio: mide cuanto ha girado el cuerpo (para contar vueltas)
# ============================================================================
def gyro_raw(dog):
    g = getattr(dog, "gyroData", None)
    try:
        return [float(v) for v in g[:3]]
    except Exception:
        return None


def gyro_bias(dog, seconds=1.0):
    """Promedio del giroscopio con el robot quieto."""
    samples, end = [], time.time() + seconds
    while time.time() < end:
        g = gyro_raw(dog)
        if g is not None:
            samples.append(g)
        time.sleep(0.01)
    return np.mean(samples, axis=0).tolist() if samples else None


class Gyro(threading.Thread):
    def __init__(self, dog, axis, scale, bias):
        super().__init__(daemon=True)
        self.dog, self.axis, self.scale, self.bias = dog, axis, scale, bias
        self.yaw = 0.0          # grados, + = izquierda
        self.running = True

    def run(self):
        t = time.time()
        while self.running:
            time.sleep(0.01)
            now = time.time()
            g = gyro_raw(self.dog)
            if g is not None:
                self.yaw += (g[self.axis] - self.bias[self.axis]) * self.scale * (now - t)
            t = now


def load_calib():
    try:
        with open(CALIB_FILE) as f:
            return json.load(f)
    except Exception:
        return None


# ============================================================================
# Seguimiento con la cabeza (hilo propio)
# ============================================================================
class HeadTracker(threading.Thread):
    YAW_MAX = 85
    PITCH_MIN, PITCH_MAX = -30, 25

    def __init__(self, robot, camw, args):
        super().__init__(daemon=True)
        self.r, self.cam, self.a = robot, camw, args
        self.lock = threading.Lock()
        self.running = True
        self.yaw, self.pitch = 0.0, float(args.head_pitch)
        self.history = [(time.time(), 0.0, float(args.head_pitch))]
        self.last_fid = -1
        self.bearing = None      # grados: 0 = al frente, + = izquierda
        self.size = None
        self.seen_time = 0.0
        self.last_side = 1
        self.scan_dir = 1
        self.sent = (None, None)

    def state(self):
        with self.lock:
            return self.bearing, self.size, time.time() - self.seen_time, self.last_side

    def stop(self):
        self.running = False

    def _pose_at(self, t):
        times = [h[0] for h in self.history]
        i = max(0, bisect.bisect_right(times, t) - 1)
        return self.history[i][1], self.history[i][2]

    def run(self):
        period = 1.0 / self.a.track_hz
        while self.running:
            t_loop = time.time()
            self.tick()
            time.sleep(max(0.0, period - (time.time() - t_loop)))

    def tick(self):
        """Un ciclo de seguimiento (se llama ~track_hz veces por segundo)."""
        a = self.a
        period = 1.0 / a.track_hz
        if True:
            t_loop = time.time()
            det, t_det, fid = self.cam.latest()
            new = fid != self.last_fid
            self.last_fid = fid
            age = t_loop - t_det
            if det is not None and age < 0.4 and new:
                yaw_then, pitch_then = self._pose_at(t_det)
                bearing = yaw_then - det.ex * a.hfov / 2
                elev = pitch_then - det.ey * a.vfov / 2
                self.yaw += a.track_gain * (bearing - self.yaw)
                self.pitch += a.track_gain * (elev - self.pitch)
                with self.lock:
                    self.bearing, self.size, self.seen_time = bearing, det.size, t_det
                    self.last_side = 1 if bearing >= 0 else -1
                self.scan_dir = self.last_side
            elif age > a.lost_scan and age < a.lost_hold and self.bearing is not None:
                # Recien perdida: mirar donde se vio por ultima vez
                # (el cuerpo va a girar hacia alla).
                self.yaw += 0.3 * (max(-self.YAW_MAX, min(self.YAW_MAX, self.bearing)) - self.yaw)
            elif age > a.lost_scan:
                # Perdida hace rato: barrer con la cabeza.
                self.yaw += self.scan_dir * a.scan_speed * period
                if abs(self.yaw) >= self.YAW_MAX:
                    self.scan_dir *= -1
                self.pitch += (a.head_pitch - self.pitch) * 0.1
            self.yaw = max(-self.YAW_MAX, min(self.YAW_MAX, self.yaw))
            self.pitch = max(self.PITCH_MIN, min(self.PITCH_MAX, self.pitch))
            y, p = round(self.yaw, 1), round(self.pitch, 1)
            if self.sent[0] is None or abs(y - self.sent[0]) >= 0.8 or abs(p - self.sent[1]) >= 0.8:
                self.r.head(y, p)
                self.sent = (y, p)
            self.history.append((time.time(), self.yaw, self.pitch))
            if len(self.history) > 60:
                self.history = self.history[-60:]


# ============================================================================
# Cerebro: decide los pasos sin detenerse a mirar
# ============================================================================
class Brain:
    def __init__(self, robot, camw, tracker, args, gyro=None):
        self.r, self.cam, self.trk, self.a = robot, camw, tracker, args
        self.gyro = gyro
        self.gyro_start = None
        self.lock_bearing = self.cur_bearing = 0.0
        self.phase = "BUSCAR"
        self.orbit_locked = False
        self.turns_since = 0          # giros (izq +1, der -1) desde la ultima vista
        self.orbit_angle = 0.0        # grados recorridos alrededor de la botella
        self.last_bearing = 0.0
        self.turn_est = args.deg_per_turn
        self.turn_samples = deque(maxlen=11)
        self.pending = None           # (signo, rumbo_antes) para medir un giro
        self.busy = False
        self.done_time = 0.0
        self.fresh = False
        self.last_search_turn = -1e9

    def set_phase(self, p):
        if p != self.phase:
            log(f"=== {p} ===")
            self.phase = p
            self.r.leds({"BUSCAR": "yellow", "ACERCARSE": "cyan", "RODEAR": "green"}[p])
            if p == "RODEAR" and not self.orbit_locked:
                self.r.bark()

    def turn(self, sign, n=1, measure_from=None):
        self.r.queue("turn_left" if sign > 0 else "turn_right", n)
        if self.orbit_locked:
            self.turns_since += sign * n
        if measure_from is not None and n == 1:
            self.pending = (sign, measure_from)

    def _measure_turn(self, bearing, seen_time):
        """Calibra cuantos grados gira el robot por paso, usando la camara."""
        if self.pending is None:
            return False
        now = time.time()
        if seen_time >= self.done_time + 0.03:
            sign, before = self.pending
            self.pending = None
            delta = (before - bearing) * sign
            if 4 <= delta <= 40:
                self.turn_samples.append(delta)
                self.turn_est = float(np.median(self.turn_samples))
            return False
        if now - self.done_time < 0.35:
            return True               # esperar un cuadro fresco
        self.pending = None
        return False

    def laps(self):
        if self.gyro is not None and self.gyro_start is not None:
            # angulo alrededor de la botella = giro del cuerpo (IMU) + cambio de rumbo a la botella
            d = (self.gyro.yaw - self.gyro_start) + (self.cur_bearing - self.lock_bearing)
            return d / 360.0
        return self.orbit_angle / 360.0                         # estimado con la camara

    def _update_orbit(self, bearing):
        """Angulo alrededor de la botella = rumbo del cuerpo + rumbo a la botella.
        Se acumula en pedazos de -180..180 para que girar en el lugar buscando
        la botella no cuente como vuelta."""
        d = self.turns_since * self.turn_est + (bearing - self.last_bearing)
        d = (d + 180.0) % 360.0 - 180.0
        self.orbit_angle += d
        self.turns_since = 0
        self.last_bearing = bearing

    def step(self):
        a = self.a
        bearing, size, age, side = self.trk.state()
        if bearing is not None and self._measure_turn(bearing, time.time() - age):
            return None
        lost = bearing is None or age > a.lost_time
        fresh = bearing is not None and age < 0.3
        self.fresh = fresh

        if lost:
            if self.phase == "RODEAR" and age < a.lost_time * 3:
                # Girar hacia el lado donde se vio por ultima vez.
                self.turn(side)
                return f"perdida (rodeando): giro {'izq' if side > 0 else 'der'}"
            self.set_phase("BUSCAR")
            if self.cam.frame_id == 0:
                time.sleep(0.5)
                return "esperando camara"
            if time.time() - self.last_search_turn < a.search_pause:
                return None           # dejar que la cabeza barra con calma
            self.last_search_turn = time.time()
            self.turn(side, 2)
            return "buscando: giro cuerpo"

        if fresh:
            self.cur_bearing = bearing
        if self.orbit_locked and fresh:
            self._update_orbit(bearing)
        if self.phase == "BUSCAR":
            self.set_phase("RODEAR" if self.orbit_locked else "ACERCARSE")

        if self.phase == "ACERCARSE":
            m = bearing if fresh else None
            if bearing > a.face_tol:
                self.turn(+1, measure_from=m)
                act = "girar izq hacia botella"
            elif bearing < -a.face_tol:
                self.turn(-1, measure_from=m)
                act = "girar der hacia botella"
            elif size > a.target_size * 1.5:
                self.r.queue("backward")
                act = "muy cerca: atras"
            elif size < a.target_size * 0.9:
                self.r.queue("forward", 2 if size < a.target_size * 0.5 else 1)
                act = "avanzar"
            else:
                self.set_phase("RODEAR")
                return "distancia correcta"
            return f"{act} (rumbo={bearing:+.0f} tam={size:.2f} giro~{self.turn_est:.0f}gr)"

        # --- RODEAR: botella a la izquierda (rumbo ~ +orbit_bearing) ---
        err_b = (bearing - a.orbit_bearing) / 30.0
        size_err = (size - a.target_size) / a.target_size
        score = err_b * a.k_angle - size_err * a.k_dist   # > 0 = girar izq
        if not self.orbit_locked and abs(bearing - a.orbit_bearing) < 25:
            self.orbit_locked = True
            self.last_bearing, self.turns_since, self.orbit_angle = bearing, 0, 0.0
            log("[RODEAR] en posicion, empiezo a contar la vuelta")
            if self.gyro:
                self.gyro_start = self.gyro.yaw
                self.lock_bearing = self.cur_bearing = bearing
        m = bearing if fresh else None
        if size > a.target_size * 1.6:
            self.r.queue("backward")
            act = "muy cerca: atras"
        elif score > 2.5 * a.turn_threshold:
            self.turn(+1, measure_from=m)
            act = "giro izq"
        elif score < -2.5 * a.turn_threshold:
            self.turn(-1, measure_from=m)
            act = "giro der"
        elif score > a.turn_threshold:
            self.turn(+1)
            self.r.queue("forward", a.orbit_forward)
            act = "izq+avanzar"
        elif score < -a.turn_threshold:
            self.turn(-1)
            self.r.queue("forward", a.orbit_forward)
            act = "der+avanzar"
        else:
            self.r.queue("forward", a.orbit_forward)
            act = "avanzar"
        return (f"{act} (rumbo={bearing:+.0f} tam={size:.2f} score={score:+.2f} "
                f"vueltas~{self.laps():.2f} giro~{self.turn_est:.0f}gr)")

    def tick(self):
        """Llamar seguido. Decide el siguiente paso cuando las patas terminan."""
        if self.r.legs_busy():
            self.busy = True
            return None
        if self.busy:
            self.busy = False
            self.done_time = time.time()
        return self.step()

    def run(self, deadline):
        while time.time() < deadline:
            msg = self.tick()
            if msg is None:
                time.sleep(0.01)
                continue
            log(f"[{self.phase}] {msg}")
            if self.a.laps > 0 and self.fresh and self.laps() >= self.a.laps:
                log(f"Mision completa: ~{self.laps():.1f} vueltas")
                return True
            if self.cam.frame_id and time.time() - self.cam.last_frame_time > 3:
                log("[CAMARA] sin cuadros nuevos hace 3 s")
            time.sleep(0.005)
        log("Tiempo maximo alcanzado")
        return False


# ============================================================================
# Modos
# ============================================================================
def run_mission(args, dog=None, opener=open_picamera, duration=None, calib="auto"):
    if calib == "auto":
        calib = load_calib()
    if calib:
        args.deg_per_turn = calib.get("deg_per_turn", args.deg_per_turn)
    if args.laps is None:
        args.laps = 1.0 if (calib and calib.get("gyro_axis") is not None) else 0.0
    robot = Robot(args, dog)
    camw = CameraWorker(args, opener)
    trk = gyro = None
    try:
        robot.do("stand")
        if calib and calib.get("gyro_axis") is not None and not args.track_only:
            bias = gyro_bias(robot.dog)
            if bias:
                gyro = Gyro(robot.dog, calib["gyro_axis"], calib["gyro_scale"], bias)
                gyro.start()
                log("[GIRO] contando vueltas con el giroscopio")
        if gyro is None and args.laps == 0 and not args.track_only:
            log("[AVISO] Sin giroscopio calibrado: dara vueltas hasta Ctrl+C. "
                "Corre --spin-test una vez para que pare solo al terminar la vuelta.")
        elif args.laps > 0:
            log(f"Objetivo: {args.laps:g} vuelta(s)")
        camw.start()
        trk = HeadTracker(robot, camw, args)
        trk.start()
        if args.track_only:
            log("SOLO CABEZA: mueve la botella; las patas no se mueven. Ctrl+C para salir.")
            end = time.time() + (duration or 1e9)
            while time.time() < end:
                b, s, age, _ = trk.state()
                if b is not None and age < 0.5:
                    log(f"rumbo={b:+.0f} grados  tam={s:.2f}  fps={camw.fps:.0f}")
                else:
                    log(f"buscando...  fps={camw.fps:.0f}")
                time.sleep(0.5)
            return None
        brain = Brain(robot, camw, trk, args, gyro)
        ok = brain.run(time.time() + (duration or args.max_minutes * 60))
        if ok:
            robot.bark()
        return brain
    except KeyboardInterrupt:
        log("Ctrl+C: deteniendo")
    finally:
        if gyro:
            gyro.running = False
        if trk:
            trk.stop()
            trk.join(timeout=1)
        camw.stop()
        camw.join(timeout=3)
        robot.close()
        log("Listo.")


def mode_sample(args):
    cam = open_picamera(args)
    try:
        cam.capture_array("main")
        img = CameraWorker(args)._fix(cam.capture_array("main"))
        h, w = img.shape[:2]
        roi = img[h // 3: 2 * h // 3, w * 2 // 5: w * 3 // 5]
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV).reshape(-1, 3)
        med = np.median(hsv, axis=0).astype(int)
        p10 = np.percentile(hsv, 10, axis=0).astype(int)
        p90 = np.percentile(hsv, 90, axis=0).astype(int)
        print(f"HSV centro: mediana H={med[0]} S={med[1]} V={med[2]}")
        print(f"rango 10%-90%: H {p10[0]}-{p90[0]}  S {p10[1]}-{p90[1]}  V {p10[2]}-{p90[2]}")
        lo = [max(0, p10[0] - 8), max(0, p10[1] - 40), max(0, p10[2] - 50)]
        hi = [min(179, p90[0] + 8), 255, 255]
        print(f"Sugerencia: --hsv-low {lo[0]} {lo[1]} {lo[2]} --hsv-high {hi[0]} {hi[1]} {hi[2]}")
        os.makedirs(SNAP_DIR, exist_ok=True)
        out = img.copy()
        cv2.rectangle(out, (w * 2 // 5, h // 3), (w * 3 // 5, 2 * h // 3), (0, 0, 255), 2)
        cv2.imwrite(os.path.join(SNAP_DIR, "sample.jpg"), out)
        print(f"Foto: {SNAP_DIR}/sample.jpg (cuadro rojo = zona medida)")
    finally:
        CameraWorker._close(cam)


def mode_calibrate(args):
    camw = CameraWorker(args)
    camw.start()
    try:
        log("CALIBRAR: sin motores. Mueve la botella frente a la camara. Ctrl+C para salir.")
        i = 0
        while True:
            time.sleep(0.5)
            det, t, fid = camw.latest()
            if det is not None and time.time() - t < 0.5:
                side = "IZQUIERDA" if det.ex < -0.2 else "DERECHA" if det.ex > 0.2 else "CENTRO"
                log(f"{det} -> {side}   fps={camw.fps:.0f}")
            else:
                log(f"sin botella   fps={camw.fps:.0f}")
            i += 1
            if i % 4 == 0:
                img, d = camw.latest_image()
                if img is not None:
                    os.makedirs(SNAP_DIR, exist_ok=True)
                    p = os.path.join(SNAP_DIR, f"calib_{i:04d}.jpg")
                    cv2.imwrite(p, annotate(img, d))
    except KeyboardInterrupt:
        pass
    finally:
        camw.stop()
        camw.join(timeout=3)


def mode_test_head(args):
    robot = Robot(args)
    try:
        robot.do("stand")
        robot.head(0, 0)
        time.sleep(1)
        log("Cabeza a +60: DEBE mirar a la IZQUIERDA del perro (si mira a la derecha: --head-sign -1)")
        robot.head(60, 0)
        time.sleep(2.5)
        log("Cabeza a pitch +20: DEBE mirar hacia ARRIBA (si mira abajo: --pitch-sign -1)")
        robot.head(0, 20)
        time.sleep(2.5)
    finally:
        robot.close()


def mode_spin_test(args, dog=None, ask=input, save=True):
    """Gira en su lugar N pasos, tu cuentas las vueltas, y se calibra."""
    robot = Robot(args, dog)
    try:
        robot.do("stand")
        robot.head(0, 0)
        log("Quieto 1 s para medir el giroscopio...")
        bias = gyro_bias(robot.dog)
        steps = args.spin_steps
        log(f"Voy a girar a la IZQUIERDA {steps} pasos. Cuenta las vueltas que da.")
        integ = [0.0, 0.0, 0.0]
        robot.queue("turn_left", steps)
        t = time.time()
        while robot.legs_busy():
            time.sleep(0.01)
            now = time.time()
            g = gyro_raw(robot.dog)
            if g is not None and bias:
                for i in range(3):
                    integ[i] += (g[i] - bias[i]) * (now - t)
            t = now
        time.sleep(0.3)
    finally:
        robot.close()
    while True:
        txt = ask("?Cuantas vueltas completas dio? (ej. 1, 1.25, 0.75): ").strip().replace(",", ".")
        try:
            spins = float(txt)
            if spins > 0:
                break
        except ValueError:
            pass
        print("Escribe un numero, por ejemplo 1.25")
    deg = spins * 360.0
    calib = {"deg_per_turn": round(deg / steps, 2), "gyro_axis": None, "gyro_scale": None}
    axis = int(np.argmax(np.abs(integ)))
    if abs(integ[axis]) > 1e-6 and bias:
        calib["gyro_axis"] = axis
        calib["gyro_scale"] = deg / integ[axis]
        log(f"Giroscopio OK (eje {axis}).")
    else:
        log("El giroscopio no respondio; contare vueltas por pasos.")
    log(f"Cada paso de giro = {calib['deg_per_turn']} grados.")
    if save:
        with open(CALIB_FILE, "w") as f:
            json.dump(calib, f, indent=2)
        log(f"Calibracion guardada en {CALIB_FILE}")
    return calib


# ============================================================================
def build_parser():
    p = argparse.ArgumentParser(description="PiDog: seguir y rodear una botella verde")
    m = p.add_mutually_exclusive_group()
    m.add_argument("--sample", action="store_true", help="medir color HSV de la botella")
    m.add_argument("--calibrate", action="store_true", help="probar deteccion sin motores")
    m.add_argument("--test-head", action="store_true", help="probar direccion de la cabeza")
    m.add_argument("--track-only", action="store_true", help="la cabeza sigue la botella, sin caminar")
    m.add_argument("--spin-test", action="store_true", help="calibrar giros y giroscopio (una sola vez)")
    p.add_argument("--spin-steps", type=int, default=24)
    # camara
    p.add_argument("--width", type=int, default=640)
    p.add_argument("--height", type=int, default=480)
    p.add_argument("--proc-width", type=int, default=320, help="ancho para procesar (mas chico = mas rapido)")
    p.add_argument("--hfov", type=float, default=54.0, help="angulo de vision horizontal")
    p.add_argument("--vfov", type=float, default=41.0, help="angulo de vision vertical")
    p.add_argument("--swap-rb", action="store_true", help="si los colores salen cambiados")
    p.add_argument("--flip", action="store_true", help="si la imagen sale de cabeza")
    p.add_argument("--mirror", action="store_true", help="si izquierda/derecha salen al reves")
    # color
    p.add_argument("--hsv-low", type=int, nargs=3, default=[35, 70, 40])
    p.add_argument("--hsv-high", type=int, nargs=3, default=[90, 255, 255])
    p.add_argument("--min-area-frac", type=float, default=0.0015)
    p.add_argument("--min-aspect", type=float, default=1.2)
    p.add_argument("--min-fill", type=float, default=0.45)
    p.add_argument("--max-width-frac", type=float, default=0.8)
    p.add_argument("--auto-frac", type=float, default=0.35, help="si mas de esta fraccion es verde, auto-ajustar")
    p.add_argument("--max-ring-green", type=float, default=0.3, help="max. fraccion verde alrededor de la botella")
    # cabeza
    p.add_argument("--head-sign", type=int, default=1, choices=[1, -1])
    p.add_argument("--pitch-sign", type=int, default=1, choices=[1, -1])
    p.add_argument("--head-pitch", type=int, default=0)
    p.add_argument("--head-speed", type=int, default=100)
    p.add_argument("--track-hz", type=float, default=20)
    p.add_argument("--track-gain", type=float, default=0.5, help="0.3 suave ... 0.8 rapido")
    p.add_argument("--scan-speed", type=float, default=50, help="grados/s al buscar con la cabeza")
    p.add_argument("--search-pause", type=float, default=1.5, help="s de pausa entre giros al buscar")
    p.add_argument("--lost-scan", type=float, default=0.8, help="s sin verla antes de barrer")
    p.add_argument("--lost-time", type=float, default=1.5, help="s sin verla para darla por perdida")
    p.add_argument("--lost-hold", type=float, default=3.0, help="s mirando donde se vio antes de barrer")
    # patas
    p.add_argument("--speed", type=int, default=95)
    p.add_argument("--deg-per-turn", type=float, default=15.0, help="valor inicial; se auto-calibra")
    p.add_argument("--face-tol", type=float, default=15.0)
    p.add_argument("--target-size", type=float, default=0.45, help="mas grande = la rodea mas cerca")
    p.add_argument("--orbit-bearing", type=float, default=75.0, help="grados a la izq donde mantener la botella")
    p.add_argument("--orbit-forward", type=int, default=1)
    p.add_argument("--k-angle", type=float, default=1.0)
    p.add_argument("--k-dist", type=float, default=1.2)
    p.add_argument("--turn-threshold", type=float, default=0.25)
    p.add_argument("--laps", type=float, default=None,
                   help="vueltas a dar (0 = sin fin). Por defecto: 1 con giroscopio calibrado; si no, sin fin")
    p.add_argument("--max-minutes", type=float, default=10)
    p.add_argument("--save-every", type=int, default=0, help="guardar foto cada N cuadros (0 = no)")
    return p


def main():
    args = build_parser().parse_args()
    if args.sample:
        mode_sample(args)
    elif args.calibrate:
        mode_calibrate(args)
    elif args.test_head:
        mode_test_head(args)
    elif args.spin_test:
        mode_spin_test(args)
    else:
        run_mission(args)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
