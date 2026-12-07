# Engineering iterations and validation — December 7, 2026

## Breakthrough: keep the camera open throughout locomotion
The team reports that GreenOrbit v3 successfully circled the green DASANI bottle after maintaining continuous camera operation. The critical change was not merely detecting the bottle once, but maintaining visual feedback while walking and turning. CameraWorker keeps Picamera2 open, continuously refreshes target detections and reconnects on capture failure. HeadTracker independently updates yaw, pitch and estimated target bearing at a nominal 20 Hz; Brain selects gait actions when the legs are available. The system therefore corrects relative proximity and orientation throughout the orbit. The original controller is preserved.

## Iteration history and evidence
| Attempt | Result | Engineering response |
|---|---|---|
| Buddy voice and movement trials | Recognized push-ups, postures, high-five, dance and scratch; noisy speech produced rejected commands. | Bounded sequences and confirmation. |
| Range-based guard and exploration | Guard detected 29.9 cm, then sensor readings became invalid. Direct diagnostic printed -2 cm thirteen times. Walk/explore were blocked. | Keep Buddy's range gate; avoid ultrasonic dependency in GreenOrbit. |
| Seven-sample range filter | Synthetic filter test passed; later physical forward command still had no valid range. | A software pass did not repair the hardware. |
| Camera checks | 640 x 480 RGB capture and separate 1280 x 720 still capture succeeded. | Use working camera for primary perception. |
| Persistent visual feedback | Team reports successful physical orbit after keeping camera open while moving. | Independent camera, head and gait workers maintain fresh feedback. |
| Concept animation | 360-degree illustrative video. | Explicitly label as conceptual, not physical evidence. |
| New offline validation | 29/29 unit and integration tests; 17 additional Buddy parser cases. | Seven additional tests cover continuous feedback and planar orbit. |

## Feedback mechanics
Default apparent bottle-height fraction: 0.45. Default leftward target bearing: +75 degrees. The robot continues forward when balanced, turns inward when the bottle is too far, turns outward when too near and reverses when excessively near. The actual correction combines bearing and apparent-size error: score = k_angle * (bearing - orbit_bearing)/30 - k_dist * (size - target_size)/target_size. Apparent size is a dimensionless distance proxy, not calibrated centimeters. The nominal head loop frequency is not a measured camera frame rate. Color and shape detection do not constitute brand recognition.

## New planar model test
Run `python3 -B -m unittest -v test_continuous_feedback`. The original Brain.step() receives perfect fresh relative bearing and apparent size from an idealized planar robot. Model starts at radius 0.55 m and heading 105 degrees; forward step 0.045 m; turn 15 degrees; apparent size = 0.45 * 0.55 / radius. Angular sweep is computed independently from the model position rather than the controller's lap estimate.

**Actual offline result (December 7): 360.16 degrees in 61 controller decisions; radius 0.407–0.550 model m. Seven new tests passed.** The earlier 22 tests also passed, as did 17 Buddy parser assertions and autonomy/scratch checks. These are idealized software results, not physical measurements; model excludes gait slip, camera noise, latency and mechanical constraints.

The team reports successful physical orbit, but the supplied hardware footage does not independently prove an uninterrupted 360-degree lap. Physical acceptance of the reconstructed Buddy runtime remains outstanding. John assisted José with code and guidance; other groups shared ideas. A separate multi-group project is not established.

Team: José Miguel Tuozzo Izaguirre; Taki Eddine Boubekri; Munachimso Benson.
