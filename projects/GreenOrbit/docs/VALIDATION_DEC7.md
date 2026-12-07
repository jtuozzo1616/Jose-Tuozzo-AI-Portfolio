# December 7, 2026 — local software validation
The following are results of the offline run of the enhanced Team Edition, not GitHub Actions or physical robot tests.
Baseline: 14 vision/runtime unit tests passed; 8 Buddy integration tests passed; 17 additional Buddy parser assertions passed; core autonomy and scratch checks passed.
New feedback tests:
test_balanced_orbit_moves_forward ... ok
test_camera_recovers_after_capture_failure ... ok
test_lost_target_reacquisition ... ok
test_planar_closed_loop_completes_orbit ... ok
test_too_far_turns_towards_bottle ... ok
test_too_near_turns_away ... ok
test_very_near_reverses ... ok
MODEL ONLY: swept=360.16 deg; radius range=0.407..0.550 model m; decisions=61
Ran 7 tests
OK
Total: 29 unit/integration tests plus 17 extra parser cases and additional core/scratch checks.
