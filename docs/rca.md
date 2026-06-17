# RCA Skeleton

## Known Failure Modes

| Failure mode | Detection | Likely root cause | Response |
|---|---|---|---|
| Docker daemon unavailable | `docker image inspect` fails | Docker Desktop stopped or WSL backend unavailable | Restart Docker outside the project execution loop; do not download images during execution. |
| Missing pinned image | Docker manifest step fails | Readiness preparation incomplete | Stop at preparation gap or adjust day-1 scope; do not pull images during execution. |
| Python import failure | `scripts/verify.ps1` import step fails | Wrong interpreter or venv drift | Repair the D-drive data-platform venv, then rerun verify. |
| Golden hash mismatch | `verify_outputs.py` fails | Workload/query changed without updating decision log | Inspect diff, update ADR/golden only if the schema/query change is intended. |
| Volatile latency | Raw benchmark latency changes | Local machine load | Treat latency as run evidence only; golden asserts deterministic result hash, not timing. |

## Current Day-1 Root Cause Boundary

No runtime downloads are allowed. If a missing dependency, dataset, or Docker image is discovered, the correct fix is to return to readiness preparation or reduce the checkpoint scope honestly.

