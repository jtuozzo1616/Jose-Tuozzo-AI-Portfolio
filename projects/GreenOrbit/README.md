# GreenOrbit v3 and Buddy Ultra 3.0 — PiDog Robotics Final Projects
Houston Community College | ITAI 2374 | December 2026

## GreenOrbit v3
Original `bottle_orbit.py` controller. Onboard camera segmentation, independent head tracking, feedback-based approach and orbit, optional gyro-assisted lap estimation, camera recovery. The ultrasonic sensor returned invalid readings; apparent image height is used as a proximity proxy, not physical centimeters.

## Buddy Ultra 3.0
Recovered original `buddy_ultra.py`, `buddy_autonomy.py` and `buddy_head_scratch.py`. These depend on the previously installed `buddy_repeat.py` and `voice_active_dog.py` runtime, whose original source was not available for this archive. Retain the existing calibrated PiDog runtime.

## Run
On a configured Raspberry Pi with PiDog, Robot HAT, Picamera2, OpenCV and NumPy, place source files under ~/pidog/examples. Stop other camera/actuator owners. Begin with --sample, --calibrate, --test-head, --track-only; optionally --spin-test. In a supervised clear area:
```bash
sudo python3 -B -u bottle_orbit.py --laps 0 --max-minutes 10
sudo python3 -B -u buddy_ultra.py --no-chat --enable-scratch
```
Run separately, not concurrently. Ctrl+C stops the orbit. The camera-only design does not provide general obstacle avoidance.

## Validation
10 GreenOrbit offline synthetic tests passed; Buddy Ultra passed 17 additional parser tests, and Buddy Autonomy passed its parser, safety and simulated rover checks. Physical full-orbit completion is student-reported, not independently established by the supplied clips. No quantitative physical accuracy, time or orbit radius is claimed.

Run `python -m unittest -v test_bottle_orbit` and `python buddy_ultra.py --self-test` offline. Physical verification requires an uninterrupted wide-shot video showing the complete circle around the bottle.
