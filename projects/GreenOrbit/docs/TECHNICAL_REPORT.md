# PiDog final technical report — repository edition

## PiDog Final Robotics Projects
### GreenOrbit v3 & Buddy Ultra 3.0

**Project team.** José Miguel Tuozzo Izaguirre • Taki Eddine Boubekri • Munachimso Benson

**Institution.** Houston Community College | ITAI 2374 | Fall 2026 | December 1, 2026

**Project 1.** GreenOrbit v3 — Autonomous Green Bottle Circumnavigation. Camera-based object detection, independent head tracking and feedback-based gait control.

**Project 2.** Buddy Ultra 3.0 — Intelligent Voice-Interactive Quadruped. Spoken commands, bounded action sequences, expressive behavior and sensor-aware motion.

**Evidence scope.** Repository edition: compact technical report reconstructed from the team submission. The full illustrated report and original recordings remain in the separate submission archive. Conceptual simulations are not physical test recordings.

**Public repository.** https://github.com/jtuozzo1616/Jose-Tuozzo-AI-Portfolio/tree/main/projects/GreenOrbit

## 01 / Executive overview
### Two complementary robotics projects

**GreenOrbit.** An onboard camera locates a green DASANI bottle, estimates its relative direction and apparent size, and drives the quadruped through search, approach and orbit phases. The original working controller is preserved byte-for-byte in the source release.

**Buddy Ultra.** A voice-driven behavior system parses requests into bounded action sequences and continues listening while motion executes. Laboratory logs document exercises, gestures, sounds, confirmation and sensor-aware stopping.

**Collaboration.** Both projects are group work by José Miguel Tuozzo Izaguirre • Taki Eddine Boubekri • Munachimso Benson. John provided José with code assistance and technical guidance. Recommendations and ideas from other groups helped refine the approach and meet project expectations. Specific individual assignments and a separate multi-group artifact have not been established.

**Evidence.** Four supplied recordings show actual robot movement. The student reports a successful physical orbit; the separately labeled 360-degree simulation illustrates intended behavior but does not independently establish a physical lap. The reconstructed Buddy runtime passed offline checks; physical acceptance remains outstanding.

## 02 / Hardware and integration
### A shared physical platform

**Platform.** PiDog quadruped, Raspberry Pi 5-class platform (BCM2712 in camera logs), Robot HAT, articulated servo mechanisms. Eight leg-servo joints provide gait and posture control; head servos orient the camera.

**OV5647 RGB camera.** 640 × 480 video and 1280 × 720 still capture confirmed in logs. GreenOrbit uses visual feedback.

**SH3001 IMU.** Initialized in Buddy; optional calibrated gyroscope-based lap estimation in GreenOrbit.

**Ultrasonic.** Initially reported 29.9 cm in guard mode; later repeated -2 cm readings. Buddy blocks forward movement and GreenOrbit intentionally avoids relying on this sensor.

**Sound direction and dual touch.** Initialized, but closed-loop use in these final recordings is not independently established.

**Actuators and resource ownership.** Servos, RGB strip and speaker are actuators. Camera, motion and voice share hardware resources, so the two programs run separately.

## 03 / GreenOrbit perception
### From pixels to a target estimate

**Image pipeline.** Picamera2 captures 640 × 480 frames and resizes them to 320 pixels wide. A 5 × 5 Gaussian blur reduces noise. OpenCV HSV bounds default to [35,70,40] and [90,255,255]. Morphological opening and closing remove noise and fill small gaps.

**Candidate scoring.** Contours are filtered by minimum area, vertical aspect ratio, fill and surrounding green fraction. Excessive green background triggers adaptive saturation filtering. A previous-target bonus and two-frame confirmation preserve target identity. This is color/shape detection, not brand recognition.

**Visual measurements.** Horizontal and vertical errors are normalized by half-frame dimensions. Bounding-box height divided by frame height is a dimensionless proximity proxy, not centimeters. Target size defaults to 0.45. Head tracking uses estimated fields of view of 54° horizontal and 41° vertical, with pose history to reduce timing mismatch.

## 04 / GreenOrbit control
### Concurrent sensing, tracking and gait

**Architecture.** CameraWorker captures frames and reconnects on failure. HeadTracker independently updates yaw and pitch at a nominal 20 Hz. Brain queues gait actions when legs become available. Locks protect shared state.

**State machine.** SEARCH: sweep head and turn toward last known side. APPROACH: align with target and move forward or backward using apparent size. ORBIT: keep target about +75° on the left while correcting bearing and size errors.

**Feedback law.** score = k_angle × (bearing − orbit_bearing)/30 − k_dist × (size − target_size)/target_size. Defaults: k_angle = 1.0, k_dist = 1.2, turn threshold = 0.25. Large corrections turn in place; smaller ones combine turns and forward gait. Lost target triggers reacquisition.

**Lap estimation.** Optional gyro integration plus bearing change estimates orbit angle; fallback uses calibrated turn increments and camera bearing. With calibrated gyro, default is one lap. Without calibration, continuous mode is bounded by maximum time (default 10 minutes) or Ctrl+C. This is not SLAM or independent localization.

## 05 / Buddy Ultra
### Voice-driven human–robot interaction

**Program stack.** buddy_ultra.py extends buddy_autonomy.py and buddy_head_scratch.py. Reconstructed buddy_repeat.py and voice_active_dog.py expose the robot, action flow and speech interfaces. These are compatibility replacements, not original hardware-tested runtime files.

**Recorded behaviors.** Terminal logs document five push-ups, stand, sit, lie, shake head, stretch, twist body, high five, dance, scratch, sleep/snoring, instrumental tunes and non-contact play-fight. One uncertain high-five request required confirmation. The listener remained active after routines.

**Calibration and safeguards.** Scratch requires visually confirmed calibration and an enable flag. Unsupported input is rejected; cancellation occurs at safe action boundaries. Guard detected an obstacle at 29.9 cm then exited on repeated failure. Exploration completed zero forward cycles when range was unavailable.

**Trade-off.** No-chat mode avoids cloud conversation dependence. Noisy speech recognition remains a limitation. Keyboard mode separates recognition from motion and range faults. Replacement runtime uses the vendor SDK without starting a second motion worker.

## 06 / Experimental evidence
### What the tests establish

**Physical evidence.** November terminal transcript reports repeated -2 cm ultrasonic values; camera check returned (480, 640, 3) and still capture 1280 × 720. Original Buddy installation generated the recorded action logs. Four December clips show actual robot movement and posture.

**Software evidence.** Previously recorded local results: 8 synthetic GreenOrbit vision tests, 6 runtime tests and 8 integration tests passed (22 total); 17 additional Buddy parser assertions and core autonomy/scratch checks passed. Mocked hardware tests cover loader, action registration, push-ups, dance, sleep, range gate, negation and scratch lock.

**Concept simulation.** The original edited demonstration includes a labeled 360-degree simulation around the DASANI bottle. The repository animation is a separately generated schematic of the intended control behavior.

**Unverified.** No measured radius, lap time, collision rate or general obstacle avoidance is claimed. Full physical orbit evidence and physical acceptance of replacement Buddy runtime are outstanding.

## 07 / Reproduction and delivery
### Run, verify, and submit

**Programs.** bottle_orbit.py; buddy_ultra.py; buddy_autonomy.py; buddy_head_scratch.py; buddy_repeat.py; voice_active_dog.py. Tests: test_bottle_orbit.py, test_runtime.py and test_integration.py.

**Dependencies.** Python, OpenCV, NumPy, Picamera2, PiDog/Robot HAT SDK, Vosk and Piper. Run bash validate_offline.sh from the project folder.

**GreenOrbit.** On calibrated PiDog, stop competing camera owners. Start with --sample, --calibrate, --test-head and --track-only. In a supervised clear area run sudo python3 -B -u bottle_orbit.py --laps 0 --max-minutes 10. Ctrl+C stops the mission. Optional --spin-test calibrates yaw.

**Buddy.** Retain original installation. Use separate test directory and HARDWARE_VALIDATION.md. Start with --camera-check and --text --no-chat --quiet; test stationary motions first. Never bypass range gate. Do not run both programs together.

**Repository.** https://github.com/jtuozzo1616/Jose-Tuozzo-AI-Portfolio/tree/main/projects/GreenOrbit

## 08 / Conclusion and acknowledgments
### Robotics is integration under uncertainty

**Technical conclusion.** GreenOrbit demonstrates an engineering response to unreliable range sensing: visual feedback, independent tracking and locomotion coordination. Buddy demonstrates bounded human–robot interaction and cautious handling of unreliable inputs.

**Group attribution.** José Miguel Tuozzo Izaguirre • Taki Eddine Boubekri • Munachimso Benson. José received code assistance and technical guidance from John; other groups contributed recommendations and ideas. The contribution statement does not invent individual assignments.

**Submission boundaries.** This repository edition is a compact re-creation of the full team report. The complete illustrated PDF, presentation and real recorded footage are retained in the separate submission archive. The replacement runtime requires hardware acceptance; a distinct multi-group project is not documented.

---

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
