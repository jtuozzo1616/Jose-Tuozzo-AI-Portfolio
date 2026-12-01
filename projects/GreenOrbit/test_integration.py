"""Hardware-free integration of the actual Buddy Ultra loader and motion worker.
Run separately from test_runtime: Buddy Ultra intentionally patches core at import.
"""
import sys
import types
import time
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
import buddy_ultra as ultra
import buddy_autonomy as core
from voice_active_dog import VoiceActiveDog


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.dog = Mock()
        self.dog.ultrasonic.read_distance.return_value = 90
        self.flow = Mock()
        self.flow.OPERATIONS = {name: {} for name in ('sit','stand','lie','push up','forward','wag tail','nod')}
        self.flow.dog_obj = self.dog
        self.vad = VoiceActiveDog(dog=self.dog, flow=self.flow, stt=Mock(), tts=Mock())
        pidog = types.ModuleType('pidog')
        action_flow = types.ModuleType('pidog.action_flow')
        action_flow.Posetures = types.SimpleNamespace(SIT='sit')
        self.sdk = patch.dict(sys.modules, {'pidog': pidog, 'pidog.action_flow': action_flow})
        self.sdk.start()
        self.addCleanup(self.sdk.stop)
        with patch('voice_active_dog.VoiceActiveDog', return_value=self.vad):
            actual = core.load_existing_vad(Path(__file__).with_name('buddy_repeat.py'))
        self.assertIs(actual, self.vad)
        self.runtime = core.BuddyRuntime(actual, core.Config(speak=False), False, False)
        self.addCleanup(self.runtime.close)

    def run_phrase(self, phrase):
        self.runtime.handle(phrase)
        deadline = time.monotonic() + 5
        while self.runtime.controller.q.unfinished_tasks and time.monotonic() < deadline:
            time.sleep(.01)
        self.assertEqual(self.runtime.controller.q.unfinished_tasks, 0, 'motion queue did not drain')
        return [c.args[0] for c in self.flow.run.call_args_list]

    def test_loader_registers_ultra_and_scratch(self):
        self.assertIn('scratch', self.flow.OPERATIONS)
        self.assertIn('sound snoring', self.flow.OPERATIONS)
        self.assertIn('melody happy', self.flow.OPERATIONS)
        self.flow.start.assert_not_called()

    def test_five_pushups(self):
        self.assertEqual(self.run_phrase('five push ups'), ['push up'] * 5)

    def test_multistep_dance(self):
        self.assertEqual(self.run_phrase('dance'), ['sit','wag tail','nod','wag tail','sit'])

    def test_invalid_ultrasonic_blocks_forward(self):
        self.dog.ultrasonic.read_distance.return_value = -2
        self.assertEqual(self.run_phrase('walk forward one step'), [])

    def test_valid_range_allows_forward(self):
        self.assertEqual(self.run_phrase('walk forward one step'), ['forward'])

    def test_negated_command_does_not_move(self):
        self.assertEqual(self.run_phrase('do not walk forward'), [])

    def test_scratch_without_calibration_is_locked(self):
        with patch.object(ultra.scratch, 'ENABLE', False):
            self.assertEqual(self.run_phrase('scratch your head'), [])

    def test_sound_routine(self):
        self.assertEqual(self.run_phrase('go to sleep'), ['lie','sound snoring'] if 'lie' in self.flow.OPERATIONS else [])

if __name__ == '__main__':
    unittest.main()
