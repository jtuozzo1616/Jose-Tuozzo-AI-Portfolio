# Physical acceptance — not yet completed
Use a separate test directory and keep the original working runtime. Back up configuration and original Python files; remove credentials before publishing. Install the calibrated SunFounder PiDog/Robot HAT SDK, Vosk, Piper, microphone, speaker and Picamera2. Run offline checks first. Keep the robot supervised on a clear level floor with access to the power switch.

| Check | Expected | Status |
|---|---|---|
| Camera check | Frame captured; no motor movement | Not run |
| Keyboard startup | Prompt, no unsolicited motion | Not run |
| Sit and stand | One commanded motion each | Not run |
| Five push-ups | Five physical cycles | Not run |
| Invalid range | Forward command blocked | Not run |
| Stop | Remaining queued actions cancelled at safe boundary | Not run |
| Voice input | Correct recognition and single execution | Not run |
| Scratch | Locked unless calibrated | Not run |
| Exit | Orderly shutdown | Not run |

Do not bypass range checks. Preserve logs of actual results. The replacement runtime is not the original hardware-tested runtime.
