#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path
import buddy_autonomy as buddy

CAL_FILE = Path.home() / '.config/pidog/head_scratch.json'

ENABLE = '--enable-scratch' in sys.argv
CALIBRATE = '--calibrate-scratch' in sys.argv

for flag in ('--enable-scratch', '--calibrate-scratch'):
    if flag in sys.argv:
        sys.argv.remove(flag)

# Poses adapted from SunFounder scratch().
# The head is not tilted to the original 70 degrees.
SIT = [30, 60, -30, -60, 80, -45, -80, 45]
PAW_UP = [30, 60, 50, 50, 80, -45, -80, 38]
PAW_LOWER = [30, 60, 45, 45, 80, -45, -80, 38]

NEUTRAL_HEAD = [0, 0, -35]
STAGES = [
    (10, 20, -25),
    (15, 30, -20),
    (20, 40, -15),
    (25, 50, -10),
]

SPEED = 25

def move_head(dog, angles):
    dog.head_move(
        [list(angles)],
        speed=SPEED,
        immediately=True
    )
    dog.wait_head_done()

def move_legs(dog, angles):
    dog.legs_move(
        [list(angles)],
        speed=SPEED,
        immediately=True
    )
    dog.wait_legs_done()

def verified_pose():
    try:
        record = json.loads(CAL_FILE.read_text())
        pose = tuple(record['head'])

        if (
            record.get('confirmed_contact') is True
            and pose in STAGES
        ):
            return pose

    except (OSError, ValueError, KeyError, TypeError):
        pass

    return None

def scratch_head(flow):
    pose = verified_pose() if ENABLE else None

    if pose is None:
        print('[SCRATCH] Locked. Calibration required.')
        return

    dog = flow.dog_obj

    print('[SCRATCH] Starting two slow head scratches.')

    try:
        dog.do_action('sit', speed=30)
        dog.wait_all_done()

        # Bring head toward paw.
        move_head(dog, pose)

        # Raise paw beside head.
        move_legs(dog, PAW_UP)

        # Two short scratching strokes.
        for _ in range(2):
            move_legs(dog, PAW_LOWER)
            move_legs(dog, PAW_UP)

    finally:
        try:
            # Withdraw paw before straightening head.
            move_legs(dog, SIT)
            move_head(dog, NEUTRAL_HEAD)
        except Exception as exc:
            print('[SCRATCH] Recovery error:', exc)
            print('Use physical power switch if unsafe.')

    print('[SCRATCH] Completed.')

# Add the new voice command.
buddy.ALIASES.insert(0, (
    re.compile(
        r'\bscratch(?: yourself| your (?:own )?head| my head)?\b',
        re.I
    ),
    'scratch'
))

buddy.ACTION_LIMITS['scratch'] = 1

buddy.COMMAND_START = re.compile(
    buddy.COMMAND_START.pattern.replace(
        '^(?:', '^(?:scratch|', 1
    ),
    re.I
)

old_interpret = buddy.Interpreter.interpret

def interpret_scratch(self, phrase):
    plan = old_interpret(self, phrase)

    if plan.kind == 'actions' and 'scratch' in plan.steps:
        if plan.steps != ('scratch',):
            return buddy.Plan(
                'say',
                say='Please request scratching by itself.'
            )

        if not ENABLE or verified_pose() is None:
            return buddy.Plan(
                'say',
                say='Head scratching is locked. Calibrate it first.'
            )

    return plan

buddy.Interpreter.interpret = interpret_scratch

old_load = buddy.load_existing_vad

def load_with_scratch(path):
    vad = old_load(path)

    from pidog.action_flow import Posetures

    vad.action_flow.OPERATIONS = dict(
        vad.action_flow.OPERATIONS
    )

    vad.action_flow.OPERATIONS['scratch'] = {
        'function': scratch_head,
        'poseture': Posetures.SIT,
    }

    return vad

buddy.load_existing_vad = load_with_scratch

def calibrate():
    print('HEAD SCRATCH CALIBRATION')
    print('Check cables, head servo, and battery first.')
    print('Use flat ground and supervise every movement.')
    print('Contact must be confirmed visually by you.')

    answer = input(
        'Type START to begin, anything else to cancel: '
    ).strip()

    if answer != 'START':
        print('Cancelled. No motors initialized.')
        return

    vad = old_load(
        Path(__file__).with_name('buddy_repeat.py')
    )

    dog = vad.dog
    contact = None

    try:
        dog.do_action('sit', speed=30)
        dog.wait_all_done()
        move_head(dog, NEUTRAL_HEAD)

        for pose in STAGES:
            print('\nNext head pose:', pose)

            answer = input(
                'Type MOVE to test this position: '
            ).strip()

            if answer != 'MOVE':
                break

            try:
                move_head(dog, pose)
                move_legs(dog, PAW_UP)

                answer = input(
                    'Paw gently touching head? '
                    '(yes/no/quit): '
                ).strip().lower()

            finally:
                move_legs(dog, SIT)
                move_head(dog, NEUTRAL_HEAD)

            if answer == 'yes':
                contact = pose
                break

            if answer != 'no':
                break

        if contact:
            CAL_FILE.parent.mkdir(
                parents=True, exist_ok=True
            )

            temp = CAL_FILE.with_suffix('.tmp')

            temp.write_text(json.dumps({
                'confirmed_contact': True,
                'head': list(contact)
            }, indent=2))

            temp.replace(CAL_FILE)

            print('[CALIBRATED] Head contact confirmed.')
            print('[CALIBRATED] Pose:', contact)

        else:
            print('[NOT CALIBRATED] Scratch remains locked.')

    finally:
        try:
            dog.close()
        finally:
            vad.stt.close()

def test_parser():
    parser = buddy.Interpreter({'scratch', 'sit'})

    expected = (
        'actions' if ENABLE and verified_pose()
        else 'say'
    )

    assert parser.interpret(
        'scratch yourself'
    ).kind == expected

    assert parser.interpret(
        'scratch your head then sit down'
    ).kind == 'say'

    assert parser.interpret(
        'do not scratch your head'
    ).kind == 'say'

    assert parser.interpret(
        'gosh yourself'
    ).kind != 'actions'

    print('[TEST] Scratch parser PASSED.')

if __name__ == '__main__':
    if '--self-test' in sys.argv:
        test_parser()
        buddy.main()
    elif CALIBRATE:
        calibrate()
    else:
        buddy.main()
