# Executed verification

Generated from retained logs by test_report.py. Counts include repeat executions; they are not unique-test totals.

| Log | Passed | Failed | Ignored | Filtered | Suites |
| --- | --- | --- | --- | --- | --- |
| local-cpu-viewer-tests.log | 393 | 0 | 26 | 0 | 41 |
| logs/full.log | 398 | 0 | 83 | 0 | 41 |
| logs/cuda-grid.log | 50 | 0 | 0 | 33 | 1 |
| logs/cuda-sort.log | 50 | 0 | 0 | 33 | 1 |
| logs/public-grid.log | 10 | 0 | 0 | 0 | 2 |
| logs/public-sort.log | 10 | 0 | 0 | 0 | 2 |
| logs/graphics.log | 4 | 0 | 0 | 0 | 1 |
| logs/particle-analytic.log | 2 | 0 | 0 | 1 | 1 |
| logs/export.log | 4 | 0 | 0 | 0 | 1 |
| logs/cache-consumers.log | 5 | 0 | 0 | 0 | 1 |
| logs/control-exact-graphics.log | 1 | 0 | 0 | 0 | 1 |
| logs/candidate-exact-graphics.log | 1 | 0 | 0 | 0 | 1 |
| logs/fine-attribution.log | 1 | 0 | 0 | 139 | 1 |
| recovery/logs/control-exact-graphics.log | 1 | 0 | 0 | 0 | 1 |
| recovery/logs/candidate-exact-graphics.log | 1 | 0 | 0 | 0 | 1 |
| recovery/logs/vertex-byte-test.log | 1 | 0 | 0 | 139 | 1 |
| recovery/legacy-pixels/viewer_pixels-control.log | 1 | 0 | 0 | 0 | 1 |
| recovery/legacy-pixels/viewer_pixels-candidate.log | 1 | 0 | 0 | 0 | 1 |
| recovery/legacy-pixels/particle_rendering-control.log | 1 | 0 | 0 | 2 | 1 |
| recovery/legacy-pixels/particle_rendering-candidate.log | 1 | 0 | 0 | 2 | 1 |

Format, strict Clippy (`cuda,viewer`, all targets, `-D warnings`), native Driver injected failure checks and native ASan/UBSan each completed with exit0. Native executables report lifecycle/injected checks passed without a numerical test count. The two ordinary export processes produced two exact matching PNG files. Legacy viewer pixels compare27 state/image records per variant; particle still/motion compares1200 per variant.

Counts are executed test instances, including repeated policies and repeated exactness checks, not unique tests. Filtered tests are not executed. Ignored suite entries are not passes even if separately selected elsewhere. No Compute Sanitizer, physical device-loss or cross-GPU campaign.

Thirty additional retention-only final4M viewer processes were omitted after the prespecified repeated1M throughput rejection. Physical device loss was not induced. Same-device destroy/error propagation was tested. No graphics sanitiser or Rust Miri run is claimed.
