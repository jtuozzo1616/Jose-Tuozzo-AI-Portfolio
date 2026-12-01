#!/usr/bin/env python3
"""Reconstructed entry point for Buddy Ultra, not the original 392-line file.
The existing Buddy loader executes this file with runpy and reads `vad`.
The full voice/keyboard loop lives in buddy_autonomy.py / buddy_ultra.py.
"""
from voice_active_dog import VoiceActiveDog

if __name__ == '__main__':
    # Avoid initializing hardware twice; Buddy Ultra loads this module itself.
    from buddy_ultra import main
    main()
else:
    vad = VoiceActiveDog()
