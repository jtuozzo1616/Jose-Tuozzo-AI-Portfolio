#!/usr/bin/env bash
# This suite requires no physical PiDog and does not actuate motors.
set -euo pipefail
cd "$(dirname "$0")"
python3 -B -m unittest -v test_runtime test_bottle_orbit
python3 -B -m unittest -v test_integration
python3 -B buddy_ultra.py --self-test
python3 -B buddy_head_scratch.py --self-test
python3 -B -m unittest -v test_continuous_feedback
