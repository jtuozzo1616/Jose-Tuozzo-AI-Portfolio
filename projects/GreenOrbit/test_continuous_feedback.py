"""Deterministic hardware-free tests of the original GreenOrbit controller.
All distances/angles in the planar model are illustrative, not measured hardware.
"""
import math
import time
import unittest
from unittest.mock import Mock
import numpy as np
import cv2
import bottle_orbit as b

class PlanarRobot:
    def __init__(self):
        self.x, self.y, self.heading = 0.55, 0.0, 105.0
        self.actions = []
    def queue(self, action, steps=1):
        self.actions.append(action)
        for _ in range(steps):
            if action == 'turn_left': self.heading += 15
            elif action == 'turn_right': self.heading -= 15
            elif action in ('forward', 'backward'):
                distance = 0.045 * (1 if action == 'forward' else -1)
                self.x += distance * math.cos(math.radians(self.heading))
                self.y += distance * math.sin(math.radians(self.heading))
    def leds(self, *args): pass
    def bark(self): pass
    def state(self):
        bearing = (math.degrees(math.atan2(-self.y, -self.x)) - self.heading + 180) % 360 - 180
        size = 0.45 * 0.55 / math.hypot(self.x, self.y)
        return bearing, size, 0.0, 1 if bearing >= 0 else -1

class ContinuousFeedbackTests(unittest.TestCase):
    def setUp(self):
        self.a = b.build_parser().parse_args([])

    def brain(self, state):
        r, c, t = Mock(), Mock(frame_id=10), Mock()
        t.state.return_value = state
        brain = b.Brain(r, c, t, self.a)
        brain.phase = 'RODEAR'
        return brain, r

    def test_balanced_orbit_moves_forward(self):
        brain, r = self.brain((75, .45, 0, 1))
        brain.step()
        r.queue.assert_called_once_with('forward', 1)

    def test_too_far_turns_towards_bottle(self):
        brain, r = self.brain((75, .30, 0, 1))
        brain.step()
        self.assertEqual(r.queue.call_args_list[0].args[0], 'turn_left')

    def test_too_near_turns_away(self):
        brain, r = self.brain((75, .60, 0, 1))
        brain.step()
        self.assertEqual(r.queue.call_args_list[0].args[0], 'turn_right')

    def test_very_near_reverses(self):
        brain, r = self.brain((75, .80, 0, 1))
        brain.step()
        r.queue.assert_called_once_with('backward')

    def test_lost_target_reacquisition(self):
        brain, r = self.brain((75, .45, 2.0, 1))
        brain.step()
        r.queue.assert_called_once_with('turn_left', 1)

    def test_camera_recovers_after_capture_failure(self):
        a = self.a
        a.save_every = 0
        good = np.zeros((240, 320, 3), np.uint8)
        cv2.rectangle(good, (130, 40), (185, 190), (0, 200, 0), -1)
        bad_cam, good_cam = Mock(), Mock()
        bad_cam.capture_array.side_effect = RuntimeError('simulated disconnect')
        good_cam.capture_array.return_value = good
        opener = Mock(side_effect=[bad_cam, good_cam])
        worker = b.CameraWorker(a, opener)
        worker.start()
        try:
            deadline = time.monotonic() + 4
            while worker.latest()[0] is None and time.monotonic() < deadline:
                time.sleep(.01)
            self.assertIsNotNone(worker.latest()[0])
            self.assertEqual(worker.reconnects, 1)
            self.assertEqual(opener.call_count, 2)
            bad_cam.close.assert_called_once()
        finally:
            worker.stop()
            worker.join(2)
        self.assertFalse(worker.is_alive())
        good_cam.close.assert_called_once()

    def test_planar_closed_loop_completes_orbit(self):
        r = PlanarRobot()
        brain = b.Brain(r, Mock(frame_id=1), r, self.a)
        brain.phase = 'RODEAR'
        previous = math.atan2(r.y, r.x)
        swept = 0.0
        radii = [math.hypot(r.x, r.y)]
        for i in range(500):
            brain.done_time = time.time() - 1
            brain.step()
            angle = math.atan2(r.y, r.x)
            swept += (angle - previous + math.pi) % (2 * math.pi) - math.pi
            previous = angle
            radii.append(math.hypot(r.x, r.y))
            if swept >= 2 * math.pi: break
        print(f'MODEL ONLY: swept={math.degrees(swept):.2f} deg; radius range={min(radii):.3f}..{max(radii):.3f} model m; decisions={i+1}')
        self.assertGreaterEqual(swept, 2 * math.pi)
        self.assertGreater(min(radii), .30)
        self.assertLess(max(radii), .85)

if __name__ == '__main__': unittest.main()
