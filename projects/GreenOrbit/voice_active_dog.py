#!/usr/bin/env python3
"""Replacement compatibility runtime for Buddy Ultra 3.0 (December 2026).
Not the original Raspberry Pi file. Uses the installed SunFounder SDK.
Motor control remains exclusively with Buddy's MotionController.
"""
from __future__ import annotations
import os
import json
from urllib.request import Request, urlopen


class LocalSpeechInput:
    def __init__(self, language='en-us'):
        self.language, self.engine = language, None

    def listen(self, stream=True):
        if self.engine is None:
            from pidog.stt import Vosk
            self.engine = Vosk(language=self.language)
        return self.engine.listen(stream=stream)

    def close(self):
        if self.engine is not None:
            self.engine.close()
            self.engine = None


class LocalSpeechOutput:
    def __init__(self, model='en_US-ryan-low'):
        self.model, self.engine = model, None

    def say(self, text):
        if self.engine is None:
            from pidog.tts import Piper
            engine = Piper()
            engine.set_model(self.model)
            self.engine = engine
        return self.engine.say(str(text))


class VoiceActiveDog:
    """Expose exactly the runtime interface consumed by buddy_autonomy.py."""
    def __init__(self, *, dog=None, flow=None, stt=None, tts=None):
        if dog is None:
            from pidog.pidog import Pidog
            dog = Pidog()
        self.dog = dog
        try:
            if flow is None:
                from pidog.action_flow import ActionFlow
                flow = ActionFlow(dog)
            if not callable(getattr(flow, 'run', None)) or not hasattr(flow, 'OPERATIONS'):
                raise RuntimeError('Installed ActionFlow does not provide the expected synchronous API.')
            self.action_flow = flow
            # The custom motion controller invokes run synchronously; do not
            # start a second action queue or background motor worker here.
            self.stt = stt if stt is not None else LocalSpeechInput()
            self.tts = tts if tts is not None else LocalSpeechOutput()
            self.with_image = False
            self.picam2 = None
        except Exception:
            self.dog.close()
            raise

    def think(self, text, disable_image=True):
        """Optional local text-only chat; never executes model-generated actions."""
        model = os.environ.get('BUDDY_OLLAMA_MODEL', '').strip()
        if not model:
            return 'Offline movement mode. Ask me for a supported movement.'
        body = json.dumps({'model': model, 'prompt': str(text), 'stream': False,
                           'system': 'Reply briefly in English. Do not issue robot actions.'}).encode()
        req = Request('http://127.0.0.1:11434/api/generate', data=body,
                      headers={'Content-Type': 'application/json'})
        with urlopen(req, timeout=30) as response:
            return str(json.load(response).get('response', ''))

    def close_camera(self):
        if self.picam2 is not None:
            try:
                self.picam2.stop()
            finally:
                self.picam2.close()
                self.picam2 = None
                self.with_image = False
