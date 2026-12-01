"""Hardware-free interface/initialization tests; not physical validation."""
import unittest
from unittest.mock import patch, Mock
from pathlib import Path
from voice_active_dog import VoiceActiveDog, LocalSpeechInput, LocalSpeechOutput
import buddy_autonomy as core

class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.dog = Mock()
        self.flow = Mock()
        self.flow.OPERATIONS = {'sit': {}, 'push up': {}}
        self.stt, self.tts = Mock(), Mock()

    def make(self):
        return VoiceActiveDog(dog=self.dog, flow=self.flow, stt=self.stt, tts=self.tts)

    def test_interface(self):
        vad = self.make()
        self.assertIs(vad.dog, self.dog)
        self.assertIs(vad.action_flow, self.flow)
        self.assertIs(vad.stt, self.stt)
        self.assertIs(vad.tts, self.tts)
        self.assertFalse(vad.with_image)
        self.flow.start.assert_not_called()
        self.flow.run.assert_not_called()

    def test_runpy_loader(self):
        vad = self.make()
        with patch('voice_active_dog.VoiceActiveDog', return_value=vad):
            loaded = core.load_existing_vad(Path(__file__).with_name('buddy_repeat.py'))
        self.assertIs(loaded, vad)

    def test_reject_bad_flow(self):
        with self.assertRaises(RuntimeError):
            VoiceActiveDog(dog=self.dog, flow=object(), stt=self.stt, tts=self.tts)
        self.dog.close.assert_called_once()

    def test_offline_chat(self):
        with patch.dict('os.environ', {'BUDDY_OLLAMA_MODEL': ''}):
            self.assertIn('Offline movement mode', self.make().think('hello'))
        self.flow.run.assert_not_called()

    def test_camera_close(self):
        vad = self.make()
        camera = Mock()
        vad.picam2 = camera
        vad.with_image = True
        vad.close_camera()
        camera.stop.assert_called_once()
        camera.close.assert_called_once()
        self.assertIsNone(vad.picam2)
        self.assertFalse(vad.with_image)

    def test_lazy_speech(self):
        stt, tts = LocalSpeechInput(), LocalSpeechOutput()
        self.assertIsNone(stt.engine)
        self.assertIsNone(tts.engine)
        stt.close()

if __name__ == '__main__':
    unittest.main()
