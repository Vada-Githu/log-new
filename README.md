# log-report (fixed)

A Terminal-Bench 2 / Harbor task: parse an Apache-style access log into a
small JSON summary report. This repo is a repaired version of a task that
shipped with several authoring defects. See below for what was wrong and how
it was fixed.

## Layout

```
task.toml
instruction.md
environment/
  Dockerfile
  access.log
solution/
  solve.sh
  solve.py
tests/
  test_outputs.py
  test.sh
```

## Defects found in the original task

1. **`task.toml`**: `artifacts` was a bare string instead of an array, and
   pointed at `/app/out.json` — a file the task never produces. The real
   output is `/app/report.json`.
2. **`environment/Dockerfile`** used `FROM python:latest`, an unpinned
   floating tag with no reproducibility guarantee.
3. **The agent image leaked the reference solution** — a full copy of the
   oracle logic (`solution_hint.py`) was baked directly into the environment
   the agent runs in, letting a trivial `cat`/execute "solve" the task with
   no real reasoning.
4. **The verifier was gameable** — it only checked that `report.json`
   existed and was non-empty, never validating any field value. A no-op
   agent that dropped one byte into that path would pass.
5. **`tests/test.sh`** wrote reward to `/app/reward.txt` instead of the
   Harbor contract path `/logs/verifier/reward.txt`, and never produced
   `ctrf.json`.
6. **`instruction.md`** was ambiguous — no output path, schema, field names,
   or numbered success criteria, so it was inconsistent with what the
   verifier actually checked.

## Fixes applied

- `task.toml`: `artifacts = ["/app/report.json"]`; `allow_internet = false`
  (task needs no network); all `[metadata]` fields retained.
- `environment/Dockerfile`: pinned to
  `python:3.12-slim@sha256:423ed6ab25b1921a477529254bfeeabf5855151dc2c3141699a1bfc852199fbf`;
  no reference solution copied into the image — only `access.log`.
- `tests/test_outputs.py`: four tests, one per `instruction.md` success
  criterion, each independently recomputing the expected stats from
  `access.log` (not delegating to `solve.py`'s own logic) so a shared bug
  can't self-verify.
- `tests/test.sh`: plain `pytest --ctrf /logs/verifier/ctrf.json`, writes
  `reward.txt` to `/logs/verifier/`, no `set -e` (so a failing pytest run
  still lets the reward-writing branch execute and correctly record `0`).
- `instruction.md`: states the exact output path, JSON schema, and four
  numbered success criteria that map 1:1 to the four tests.

## Verification evidence

Three scenarios were run against the corrected verifier:

| Scenario | Result | reward.txt | ctrf summary |
|---|---|---|---|
| Oracle (`solution/solve.py`, correct) | pass | `1` | 4 passed, 0 failed |
| Nop agent (no file produced) | fail | `0` | 0 passed, 4 failed |
| Buggy solution (`total_requests` off by one) | fail | `0` | 3 passed, 1 failed |

The buggy-solution case confirms the verifier checks real values, not just
file presence: with `total_requests` deliberately wrong, exactly one test
(`test_criterion_2_total_requests_correct`) fails while the other three
(valid JSON, `unique_ips`, `top_path`) still correctly pass.

## Running it

```bash
harbor run -p log-report -a oracle      # expect reward 1
harbor run -p log-report --agent nop    # expect reward 0
```
