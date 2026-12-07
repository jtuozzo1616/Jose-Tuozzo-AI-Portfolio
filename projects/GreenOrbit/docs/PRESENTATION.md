# PiDog presentation — repository edition

## 1. Final robotics projects: GreenOrbit v3 / Buddy Ultra 3.0
- Autonomous vision: green DASANI bottle detection, approach and orbit.
- Human–robot interaction: voice commands, movement routines and feedback.
- José Miguel Tuozzo Izaguirre • Taki Eddine Boubekri • Munachimso Benson

## 2. Platform: One robot, two control systems
- Camera: OV5647. IMU: SH3001, optional lap estimation.
- Ultrasonic, sound direction and touch initialized; range later failed.
- Actuators: leg and head servos, RGB strip, speaker.

## 3. Project 1: GreenOrbit v3: perception
- Capture 640 × 480; process at 320 pixels wide.
- HSV threshold, morphology, contour and background filters.
- Two-frame confirmation, target identity and normalized error.

## 4. Control: Search → approach → orbit
- Search: sweep head and turn toward last known target direction.
- Approach: center target and adjust apparent size toward 0.45.
- Orbit: keep bottle about 75° left; combine turns and forward gait.

## 5. Architecture: Concurrent feedback and recovery
- CameraWorker: continuous capture and automatic reconnection.
- HeadTracker: nominal 20 Hz, yaw/pitch, pose history and reacquisition.
- Brain: gait queue, optional gyro or camera-based lap estimate.

## 6. Project 2: Buddy Ultra 3.0: voice interaction
- Speech recognition → normalization → bounded plan.
- Push-ups, sit, stand, high five, dance, scratch and sound.
- Confirmation for ambiguity; listener remains active.

## 7. Diagnostics: The range sensor changed the design
- Repeated -2 cm readings; walking and exploration blocked.
- Camera verified: 640 × 480 RGB and 1280 × 720 still capture.
- GreenOrbit uses vision feedback instead of failed range input.

## 8. Validation: Evidence, not inflated metrics
- Previously recorded: 22 offline unit/integration tests passed; 17 additional parser cases.
- Hardware: terminal action logs and four actual robot videos in submission archive.
- 360° schematic is conceptual; reconstructed runtime not physically accepted.

## 9. Programs: Reproduce both systems
- GreenOrbit: bottle_orbit.py; test_bottle_orbit.py.
- Buddy: buddy_ultra.py; buddy_autonomy.py; buddy_head_scratch.py.
- Compatibility runtime: buddy_repeat.py and voice_active_dog.py.

## 10. Delivery: Repository and submission
- Public GitHub: jtuozzo1616 / Jose-Tuozzo-AI-Portfolio / projects / GreenOrbit.
- Full illustrated report, slides, video, original recordings and code in separate submission archive.
- Repository edition provides compact report, slides and conceptual video.

## 11. Takeaway: Robotics is integration under uncertainty
- Perception: find the target without relying on a broken sensor.
- Control: coordinate feedback, motion and recovery.
- Human interaction: make behavior explainable and bounded.

## 12. Collaboration & acceptance: Group work and cross-group support
- José Miguel Tuozzo Izaguirre • Taki Eddine Boubekri • Munachimso Benson
- John: code assistance and technical guidance. Other groups: recommendations and ideas.
- A distinct multi-group artifact is not identified. Physical runtime acceptance remains outstanding.

## December 7 / New engineering highlights
### Iterations: from failed range sensor to visual control
- Range-based exploration failed after repeated -2 cm readings. The synthetic range filter passed but the hardware fault persisted.
- Camera checks succeeded at 640 x 480 and 1280 x 720. Continuous camera operation enabled the reported successful orbit.
### Breakthrough: keep the camera open while walking and turning
- CameraWorker continuously acquires frames and reconnects; HeadTracker updates at nominal 20 Hz; Brain coordinates leg actions.
- Target apparent size 0.45; leftward bearing +75 degrees. Corrections inward, outward or backward are made from fresh visual feedback.
### Reproducible simulation
- Original Brain controller: planar model completed 360.16 degrees in 61 decisions, 0.407–0.550 model m.
- 7 new regression tests; 29/29 unit and integration tests; 17 extra Buddy parser cases.
- Model values are not physical measurements; full physical lap is team-reported.
