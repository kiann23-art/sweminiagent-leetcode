# Harder test report: 5 Medium puzzles, baseline vs improved

Date: 2026-12-01. Script: `run_batch.py`. Raw results: `runs/hard/results.jsonl`. Console output: `runs/hard_batch_console.txt`.

## Summary (5 lines)

1. All 30 planned runs finished (11:39 to 11:49 UTC). No 429/503 errors, no billing messages, no retries.
2. Baseline passed **10 of 15**. Improved passed **11 of 15**. That is a gap of one run.
3. One gap of one run is **not** a clear difference. 15 runs per version is a small, noisy sample.
4. 4 of the 9 failures were not wrong logic. The grader's setup breaks Python's 3-input `pow(a, b, mod)`. A side check shows those 4 answers pass once `pow` is fixed.
5. No run hit the 15-lap cap. Improved used fewer laps on average (3.4 vs 4.2).

## 1. What I ran

- Puzzles: the first 5 with difficulty "Medium" in the dataset file, in file order. No hand-picking. See `docs/decisions.md` items 19 to 33.
- Same model, same 15-lap cap, same settings. The only change: the improved version gets one more line: *"Before you finish, run your Solution on EVERY example in the problem statement and check that each output equals the expected output. Fix it if any differ."*
- 3 runs per puzzle per version, in the order baseline, improved, baseline, improved and so on.

## 2. Results table

"Passes" come from the grader's own line, `GRADER RESULT: ... passed=True/False`, saved for each run in `summary.json`. A "lap" is one call to the model.

| Puzzle | Baseline passes | Improved passes | Baseline avg laps | Improved avg laps |
|---|---|---|---|---|
| shortest-distance-after-road-addition-queries-i | 1 / 3 | 2 / 3 | 4.0 | 3.0 |
| number-of-subsequences-with-odd-sum | 1 / 3 | 0 / 3 | 3.7 | 3.0 |
| count-the-number-of-good-nodes | 3 / 3 | 3 / 3 | 4.0 | 4.7 |
| construct-string-with-minimum-cost-easy | 3 / 3 | 3 / 3 | 4.7 | 3.3 |
| find-the-power-of-k-size-subarrays-i | 2 / 3 | 3 / 3 | 4.7 | 3.0 |
| **Total** | **10 / 15** | **11 / 15** | **4.2** | **3.4** |

**Runs that hit the 15-lap cap: 0 of 30.** Every run ended with exit status `Submitted` (the agent said "done" by itself). The most laps in any run was 6.

Grader lines for the failed runs, quoted from `runs/hard_batch_console.txt`:

```
shortest-distance... baseline r1:  passed=False result='failed: '
shortest-distance... baseline r3:  passed=False result='failed: '
shortest-distance... improved r3:  passed=False result='failed: '
odd-sum baseline r2, r3:           passed=False result='failed: pow expected 2 arguments, got 3'
odd-sum improved r1, r2:           passed=False result='failed: pow expected 2 arguments, got 3'
odd-sum improved r3:               passed=False result="failed: name 'sol' is not defined"
power-of-k baseline r1:            passed=False result="failed: name 'sol' is not defined"
```

## 3. What went wrong in the failed runs

I read the agent records (`trajectory.json`) and the answer files. There were 9 failures in 3 kinds.

### Kind A: wrong idea that still passed the examples (3 runs, shortest-distance)

Puzzle: cities 0 to n-1 sit in a line. New one-way roads are added one at a time. After each road, give the shortest trip from city 0 to the last city.

Example, baseline r1 (`runs/hard/baseline/shortest-distance-after-road-addition-queries-i-r1`):
- Lap 1: it wrote `solution.py`.
- Lap 2: it tested the 2 examples. Both matched: `Output: [3, 2, 1] / Expected: [3, 2, 1]`.
- Lap 3: it said "Everything looks solid" and finished.

The idea was a shortcut. Each city keeps only ONE "best next jump", and the agent follows those jumps. That works when roads never cross each other. In this puzzle, roads CAN cross. (A harder sister puzzle, "-ii", promises they don't. The agent seems to have used the trick for that one.) I found small cases where the answers go wrong:

| Run | Small case | Agent says | Right answer |
|---|---|---|---|
| baseline r1 | 5 cities, roads 0→2, 1→3, 1→4 | 3, 3, **3** | 3, 3, **2** |
| baseline r3 | 5 cities, roads 0→2, 1→4 | 3, **3** | 3, **2** |
| improved r3 | 4 cities, roads 0→2, 1→3 | 2, **1** | 2, **2** |

In plain words: the examples were too few to catch the bad idea. The extra line ("run every example") can't help here. The examples already passed. The runs that passed (for example improved r1) used a full search (BFS) after each new road, which is always right.

### Kind B: right answer, broken by the grader's setup (4 runs, odd-sum)

All 4 answers ended with `return pow(2, n - 1, MOD)`. This is normal Python. It means "2 to the power n-1, then the remainder after dividing by MOD". But before your code, the grader runs a fixed list of imports, including `from math import *`. That swaps Python's `pow` for `math.pow`, which only takes 2 inputs. So the grader printed `pow expected 2 arguments, got 3`.

The agent could not see this. In its own folder, `pow` worked, and its tests passed.

**Side check (not counted in the table):** I copied those 4 answers to the scratchpad, added one line (`from builtins import pow`) to put the normal `pow` back, and ran the same grader. All 4 printed `GRADER RESULT: task_id=number-of-subsequences-with-odd-sum passed=True result='passed'`. So the logic was right. If you count these as passes, the score becomes baseline 12/15, improved 13/15. The gap is still one run.

### Kind C: test lines left in the answer file (2 runs)

Example, baseline r1 of power-of-k (`runs/hard/baseline/find-the-power-of-k-size-subarrays-i-r1`). The agent put its tests at the bottom of `solution.py`. The first tests were inside a safe block (`if __name__ == '__main__':`), and they create `sol`. The grader skips that block. Then the agent added 3 more test lines *outside* the block, and those use `sol`. When the grader loads the file, `sol` was never made, so it crashed: `name 'sol' is not defined`. The answer logic itself was fine. The agent ran the file as a script, so it never saw the crash.

The same thing happened in improved r3 of odd-sum. (That run also used the 3-input `pow`.)

## 4. Did the improved version do better?

**About the same.** Improved passed 11 of 15 and baseline 10 of 15. That is one run apart. With only 15 runs per version, one run is well within luck. If you ran it again, the order could flip. **I am not claiming a real difference.**

Three more points:
- **The extra line did not touch the main cause of failure.** Every run in BOTH versions ran Python to test its code (15/15 each). The examples mostly passed. The failures came from cases the examples don't cover (Kind A), from the grader's setup (Kind B), or from leftover test lines (Kind C). "Run the examples" can't fix any of those.
- **Improved used fewer laps** (3.4 vs 4.2 on average). This was not expected. It could be luck too.
- **The Easy test showed nothing, and this one showed little.** Medium puzzles did make room for failures (9 of 30), so this test was more useful than the last one.

A better extra line to try next (an idea only, not tested): "Also test a few small cases you make up yourself, and keep solution.py free of test code."

## 5. What was NOT checked

- **No large sample.** 30 runs in all, one model, one day. No statistics test.
- **Only 5 puzzles, all Medium.** Hard puzzles were not tried.
- **The pow side check** used a changed copy in the scratchpad. It is a diagnosis, not an official result. The table keeps the grader's real output.
- **I did not check Google billing.** mini's cost estimate for all 30 runs adds up to about $0.15. You told me to ignore that number. No run log had any billing, payment, upgrade or per-day quota message (the batch guard checked each one).
- **I did not check every command against the work-folder rule.** I read 5 records closely, not all 30.
- **The small "wrong answer" cases in Kind A** came from my own brute-force check, not from the official grader. They only explain why the grader said `failed`.
- **No commit, no push**, as you asked. The new files are only on disk.

## 6. Key scan of saved run files

I scanned all **359 files** under `runs/` (old and new):
- `AIza` or `sk-` text: **0 files**.
- `KEY=` / `TOKEN=` / `SECRET=` followed by a value: **0 hits**.
- `GEMINI_API_KEY` and `GOOGLE_API_KEY` appear 40 times each in `trajectory.json` files, **always with an empty value** (length 0). Those are our "hide the key" settings.
- Long random-looking strings: all are inside Gemini's own message fields (`tool_calls.id`, `tool_call_id`, `thought_signature`). These are IDs and coded model notes, not keys.

**Result: no key-like text found.** No key was printed while I scanned.
