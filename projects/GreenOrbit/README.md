# PiDog final robotics projects — Team Edition
Houston Community College | ITAI 2374 | Fall 2026

**Project team:** José Miguel Tuozzo Izaguirre, Taki Eddine Boubekri, Munachimso Benson.

## Projects
- **GreenOrbit v3 — Autonomous Green Bottle Circumnavigation.** Original `bottle_orbit.py` preserved unchanged; HSV segmentation, camera recovery, independent head tracking, locomotion feedback and optional IMU lap estimation. Apparent target size is a proximity proxy, not a calibrated distance.
- **Buddy Ultra 3.0 — Intelligent Voice-Interactive Quadruped.** Offline command parsing, action sequences, sound routines, guarded movement, and calibrated scratch behavior. Two reconstructed runtime compatibility modules are provided; these are not the original Raspberry Pi files.

## Collaboration
John provided assistance through code and technical guidance. Recommendations and ideas from other groups helped the team refine its projects and work toward final project expectations. Individual task allocation and any separate multi-group project are not established.

## Programs and hardware
`bottle_orbit.py`, `buddy_ultra.py`, `buddy_autonomy.py`, `buddy_head_scratch.py`, `buddy_repeat.py`, `voice_active_dog.py`.
Raspberry Pi, Robot HAT, OV5647 camera, SH3001 IMU, ultrasonic sensor, sound direction module, dual touch sensors, servos, LEDs and speaker. Sound direction and touch initialization alone do not establish integration into the final algorithms. The ultrasonic sensor returned -2 cm during diagnostics. Buddy blocks unsafe forward motion; GreenOrbit does not depend on ultrasonic range.

## Run and validate
Install the SunFounder PiDog SDK, Picamera2, OpenCV, NumPy, Vosk and Piper models on a calibrated Raspberry Pi. Use a separate test directory; do not overwrite the installed working runtime. Run programs separately in a supervised clear area.
```bash
python3 -B -m unittest -v test_runtime test_bottle_orbit
python3 -B -m unittest -v test_integration
python3 -B buddy_ultra.py --self-test
python3 -B buddy_head_scratch.py --self-test
# Hardware, after calibration and supervised acceptance:
sudo python3 -B -u bottle_orbit.py --laps 0 --max-minutes 10
sudo python3 -B -u buddy_ultra.py --text --no-chat --quiet
```
The local Team Edition passed 22 unit/integration tests and 17 additional parser assertions, plus autonomy and scratch checks. These are software-only results. See HARDWARE_VALIDATION.md. Do not bypass range checks or run in an obstructed area.

## Deliverables
The Team Edition archive contains the technical report, slides, edited video, four original physical recordings, and a separately labeled 360-degree concept simulation. The simulation is not physical proof of a complete lap. Binary deliverables are distributed in the submission archive; they are not yet hosted here. The code in this repository is a source release; use the archive for the complete submission.
