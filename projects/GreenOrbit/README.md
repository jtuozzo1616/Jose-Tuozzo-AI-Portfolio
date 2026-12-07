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

## Engineering breakthrough — December 7 update
**Continuous camera operation was the decisive change.** The team reports the robot successfully circled the green DASANI bottle after the camera was kept open during locomotion. Fresh target bearing and apparent size allowed corrections while walking and turning, rather than relying on failed ultrasound or isolated images.

[Iteration history, failed attempts, feedback architecture and new simulation](docs/ITERATION_AND_VALIDATION.md). The original controller completed a 360.16-degree planar-model lap in 61 decisions. Seven new hardware-free tests passed, raising the total to 29 unit/integration cases, plus 17 extra Buddy parser assertions. The model is not a physical distance or lap measurement.

## Run and validate
Install the SunFounder PiDog SDK, Picamera2, OpenCV, NumPy, Vosk and Piper models on a calibrated Raspberry Pi. Use a separate test directory; do not overwrite the installed working runtime. Run programs separately in a supervised clear area.
```bash
python3 -B -m unittest -v test_runtime test_bottle_orbit
python3 -B -m unittest -v test_integration
python3 -B -m unittest -v test_continuous_feedback
python3 -B buddy_ultra.py --self-test
python3 -B buddy_head_scratch.py --self-test
# Hardware, after calibration and supervised acceptance:
sudo python3 -B -u bottle_orbit.py --laps 0 --max-minutes 10
sudo python3 -B -u buddy_ultra.py --text --no-chat --quiet
```
The local Team Edition passed 29 unit/integration tests and 17 additional parser assertions, plus autonomy and scratch checks. These are software-only results. See HARDWARE_VALIDATION.md. Do not bypass range checks or run in an obstructed area.

## Deliverables — repository edition

| Artifact | Link |
|---|---|
| Technical report (11-page compact PDF) | [Download PDF](docs/PiDog_Technical_Report_Repository.pdf) |
| Technical report (read online) | [Markdown report](docs/TECHNICAL_REPORT.md) |
| Presentation (15-slide compact PowerPoint) | [Download PPTX](docs/PiDog_Presentation_Repository.pptx) |
| Presentation outline | [Read slides](docs/PRESENTATION.md) |
| Concept demonstration (18-second schematic, AVI) | [Download video](media/PiDog_Concept_Demonstration.avi) |
| Animated schematic preview | [View GIF](media/PiDog_Concept_Preview.gif) |
| Engineering update (Dec 7) | [Detailed iteration history and simulation](docs/ITERATION_AND_VALIDATION.md) |
| New tests | [Continuous-feedback regression tests](test_continuous_feedback.py) |
| Software results | [Validation summary](docs/VALIDATION_DEC7.md) |
| Media scope | [Evidence and publication notes](media/README.md) |

![Conceptual animation of GreenOrbit and Buddy, not physical footage](media/PiDog_Concept_Preview.gif)

The repository edition recreates the technical content in lightweight PDF and PowerPoint files and includes a newly generated conceptual animation. These are **not** the original illustrated report, original slide deck, or edited 2:30 hardware demonstration. Those files and the four original physical recordings remain in the separate Team Edition submission archive. The conceptual animation shows the intended 360-degree trajectory and Buddy's command pipeline, not a measured hardware result. Physical acceptance of the replacement runtime and a separately identified multi-group project remain unverified.


The enhanced full Team Edition (11-page report, 15-slide deck, edited 2:52 video and original clips) is distributed separately; the compact repository PDF and PowerPoint include the December 7 update, as do the Markdown versions. The full illustrated files and edited 2:52 MP4 remain in the separate archive.
