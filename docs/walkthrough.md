# Walkthrough

Short notes for each checkpoint. What I did, what I saw, and why it matters.

**Words used here**
- **Agent loop**: the model reads the puzzle, runs a command, sees the result, and repeats. One time through is a **lap**.
- **Grader**: code that runs your answer against hidden tests and says pass or fail.
- **JSONL**: a text file with one data record per line.
- **.gz**: a zipped (compressed) file.
- **Split**: a group of puzzles. "Test" and "train" are two splits.

---

## Checkpoint 0: Look around (read-only)

I listed both folders and checked the tools. Your repo has `task.txt`, `solution.py`, the two_sum files, and a junk `__pycache__` folder. `preds.jsonl` did **not** exist. The dataset folder has 8 zipped puzzle files. `eval_lcd`, `mini` and mini-swe-agent 2.4.6 are installed. The key file `.env` exists. I did not open it. This matters because every later step uses these pieces. Now we know they are really there.

## Checkpoint 1: What the grader needs, and the first real grade

I read the dataset README and the grader code (`eval_lcd/evaluate.py`, `execution.py`). The grader builds one program. First come the puzzle's `prompt` (it already has `from typing import *` and other imports). Next comes **your answer**, and last the puzzle's `test` code. So your answer does **not** need imports, but it **does** need the full `class Solution`. I found two problems with running the `eval_lcd` command on one puzzle. (1) It demands answers for **all** 228 puzzles in the split, or it stops with `"Some problems are not attempted."` (2) The first time it runs, it unzips a file into the dataset folder, which we keep read-only. So I wrote `grade.py`. It uses the **same grading function** inside eval_lcd, but with a one-puzzle list kept in your repo. Your `solution.py` for `snake-in-matrix` (v0.3.1 test split) got: `{'pass@1': np.float64(1.0)}` and `GRADER RESULT: task_id=snake-in-matrix passed=True result='passed'`. I also gave it a wrong answer on purpose. It said `passed=False`. So the grader really checks the code. This matters because the grader is the judge of the whole project, so it has to be correct.

*Side note:* importing the grader made Python write a cache folder, `/workspaces/LeetCodeDataset/eval_lcd/__pycache__/`. It is harmless. I did not delete it. Later runs use `PYTHONDONTWRITEBYTECODE=1` so it won't happen again.

## Checkpoint 2: run_one.py

I read `mini --help` and mini's own code. Facts:
- `-y` / `--yolo` turns off the "confirm each command" question.
- `--exit-immediately` skips the "are you sure you are done?" question.
- `-o` sets where the **trajectory** is saved. The trajectory is the full record of the run: every message and every command.
- mini runs the model's commands right on this computer, in a folder we choose.
- Its built-in limits: no lap limit, and a $3 cost limit.

`run_one.py` loads the puzzle, makes an empty folder `runs/<task_id>/work/`, and runs mini there. Then it reads `solution.py` and grades it. The extra settings file `lcd_agent.yaml` caps each run at 15 laps. It also hides the API key from the commands the model runs.

**Result.** I ran `python run_one.py snake-in-matrix baseline`. The agent took 3 laps. Lap 1: it wrote `solution.py`. Lap 2: it wrote and ran a small test of two examples, which printed `All tests passed!`. Lap 3: it said it was done. The grader printed `GRADER RESULT: task_id=snake-in-matrix passed=True result='passed'`. So the whole pipe works: puzzle in, agent, answer file, grader, PASS. **But** the run also reported `cost=0.0026316`. Your rule says to stop all Gemini runs if a cost is above $0.00, so I stopped. This number is mini's *estimate*. It multiplies the text sent and received by a public price list (`cost_tracking: 'default'`). It does not prove Google charged you. I can't see your Google billing from here.

## Checkpoint 3: 5 easy puzzles, baseline and improved

After the first run, I paused for the cost check. You checked your billing ($0) and said go on. I ran the other 4 baseline puzzles, then all 5 again with the one extra line ("run your Solution on EVERY example before you finish"). **All 10 runs passed.** I saw the grader print `passed=True result='passed'` for each one. Laps were almost the same: baseline 2 to 4 (15 in total), improved 3 every time (15 in total). This matters, and it also shows a limit. These 5 puzzles are too easy to show whether the extra line helps. When everything already passes, there is no room to get better. (This is called a **ceiling effect**.)

| task_id | baseline | improved | laps (base / impr.) |
|---|---|---|---|
| snake-in-matrix | PASS | PASS | 3 / 3 |
| count-substrings-that-satisfy-k-constraint-i | PASS | PASS | 3 / 3 |
| final-array-state-after-k-multiplication-operations-i | PASS | PASS | 4 / 3 |
| find-the-key-of-the-numbers | PASS | PASS | 2 / 3 |
| check-if-two-chessboard-squares-have-the-same-color | PASS | PASS | 3 / 3 |

## Checkpoint 4: Final report

See `docs/final-report.md`. No agent run failed, so there was no real failure to study. Instead, the report explains the wrong answer I planted on purpose in Checkpoint 1. I read all 10 run records. Every command the agent ran stayed in its own work folder. I scanned all saved files for API key text and found none. This matters because run records may be shared later, and a leaked key in one of them would be a real problem.

## Checkpoint 5: Harder test (5 Medium puzzles, 3 runs each)

**What I did.** I wrote `run_batch.py`. It runs the first 5 Medium puzzles, 3 times each, with both versions: 30 runs in one go. It reuses `run_one.py` and `grade.py`, so both versions get exactly the same setup. Results are in `runs/hard/` and `docs/harder-test-report.md`.

**What this step showed.**
- Medium puzzles DO make the agent fail: 9 of 30 runs failed. The Easy test had 0 failures.
- Baseline passed 10/15 and improved passed 11/15. That is about the same. One run apart is luck-sized.
- Most failures were not "forgot to run the examples". The agent ran tests every time. It failed because the examples were too few to catch a wrong idea, or because the grader's setup breaks `pow(a, b, mod)`, or because it left test lines in the answer file.

**Why it matters.** A fix should target the real cause. "Run the examples" doesn't help when the examples already pass. Also, a test can fail for reasons that have nothing to do with the agent (the `pow` problem). So always read a few failures before you trust a score.

## Checkpoint 6: Hard2 test (two new one-line fixes)

**What I did.** I tried two new extra lines on the same 5 Medium puzzles, 3 runs each, 30 runs in all. "fixtests" says: keep test code out of solution.py. "suggested" says: test a few made-up cases too, and keep solution.py free of test code. Full report: `docs/hard2-report.md`.

**What this step showed.**
- Both new versions passed 12 of 15, a bit more than the old 10 and 11. That gap is only 1 or 2 runs, which is noise.
- The "leftover test lines" failure went away (0 of 30 new runs).
- The grader's `pow` problem is now the biggest cause of failure. No prompt line fixes it, because the agent can't see the grader's setup. With `pow` fixed, fixtests got 15/15 and suggested got 14/15.
- The 403 errors from your AI Studio page are not in any run file.

**Why it matters.** A one-line fix can remove one kind of mistake (here, test lines left in the answer file). But it can't fix a problem in the test setup itself. To learn more, the next step would be either more runs per version or a fix for the `pow` problem. A fix like that is a change to the grading, so you would need to decide it.
