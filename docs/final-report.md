# Final Report

## 5-line summary
1. The whole pipeline works: puzzle, then agent (Gemini via mini), then `solution.py`, then the real grader, then PASS/FAIL.
2. Baseline: **5 of 5 passed**. Improved (one extra instruction): **5 of 5 passed**. Both used 15 laps in total.
3. So the improvement showed **no measurable effect**. These Easy puzzles are too easy, because everything passes either way (a "ceiling effect").
4. 10 Gemini runs, the full budget. No 429/503 errors. mini's cost *estimate* was about $0.002 to $0.003 per run. Your Google billing page showed $0.
5. No API key text in any saved file, and every agent command stayed inside its own work folder.

## Results table

| task_id | baseline | improved | laps (baseline / improved) |
|---|---|---|---|
| snake-in-matrix | PASS | PASS | 3 / 3 |
| count-substrings-that-satisfy-k-constraint-i | PASS | PASS | 3 / 3 |
| final-array-state-after-k-multiplication-operations-i | PASS | PASS | 4 / 3 |
| find-the-key-of-the-numbers | PASS | PASS | 2 / 3 |
| check-if-two-chessboard-squares-have-the-same-color | PASS | PASS | 3 / 3 |
| **Total** | **5 / 5** | **5 / 5** | **15 / 15** |

Every PASS above comes with a grader line like `GRADER RESULT: task_id=<id> passed=True result='passed'`, and I saw each one. Records: `runs/baseline/<task_id>/` and `runs/improved/<task_id>/`, each with `preds.jsonl_results.jsonl` and `summary.json`.

**Caution: this is a tiny, noisy test.** Each puzzle ran only once per version. A model can pass a puzzle once and fail it the next time. 5 vs 5 cannot tell us whether the extra line helps, hurts, or does nothing.

## What changed between runs
Exactly one thing: one extra line in the task text for the improved runs:
> Before you finish, run your Solution on EVERY example in the problem statement and check that each output equals the expected output. Fix it if any differ.

The model, the 15-lap cap, the cost cap and the puzzles were all the same. The agent's behavior barely changed. Both versions ran Python 6 times in total. In both versions, the agent sometimes tested examples and sometimes checked almost nothing before submitting. For example, the baseline `find-the-key-of-the-numbers` run finished in just 2 laps.

## One failure, explained in plain words
No agent run failed. So this is the wrong answer I **planted on purpose** in Checkpoint 1. I changed the last line of your snake answer to `return (r * n) + c + 1`, which is one cell too far. The grader glued together: the imports, then this answer, then the puzzle's hidden test function (a list of `assert` lines, like `assert candidate(n = 2, commands = ['RIGHT', 'DOWN']) == 3`). The first assert got 4 instead of 3, so Python stopped with an error. The grader printed `passed=False result='failed: '`. The text after `failed:` is empty because those assert lines have no message. So the grader tells you *that* an answer failed, but not *which* test. To find out which one, you would run the test lines yourself.

## Saw (exact output)
- Your own `solution.py`: `{'pass@1': np.float64(1.0)}` / `GRADER RESULT: task_id=snake-in-matrix passed=True result='passed'`
- Planted wrong answer: `{'pass@1': np.float64(0.0)}` / `GRADER RESULT: task_id=snake-in-matrix passed=False result='failed: '`
- Agent runs: 10 times `exit_status=Submitted`, then `passed=True result='passed'`, then `PASS` (full list in `docs/walkthrough.md`).
- Key scan: `Key scan: no key-like text in runs/, docs/, scripts.` The only `API_KEY` words in run files are our blank hiding settings (value length 0).

## Not verified
- **Whether the improvement helps.** Easy puzzles can't show it. Medium or Hard puzzles, run several times each, would be needed.
- **Real cost.** mini's numbers are price-list estimates. You checked billing once ($0). I can't see your billing.
- **The plain `eval_lcd` command** on our files. `grade.py` uses its internal grading function instead (see `docs/decisions.md` #1). The grading logic is the same, but not called through the command.
- **A hard sandbox.** The agent's commands stayed in their folders this time (I checked all 10 records). Nothing forces that.
- The "example-checks" counts I used to compare behavior are a rough text search, not exact.

## Files (all inside your repo)
- `grade.py`: grades one answer with eval_lcd's grading function.
- `run_one.py`: one puzzle, start to finish. `python run_one.py <task_id> [baseline|improved]`
- `lcd_agent.yaml`: lap cap, cost cap, key hiding.
- `.gitignore`: skips Python cache files.
- `runs/snake-in-matrix-manual/`: the grade of your own solution.py.
- `runs/baseline/…`, `runs/improved/…`: the 10 agent runs.
- `docs/walkthrough.md`, `docs/dataflow.md`, `docs/decisions.md`, this file.

Nothing was installed, committed or pushed. The only deletes were the two `__pycache__` folders you approved.

## Next
1. To really test the improvement, use harder puzzles (for example 5 Medium ones) and run each version 2 or 3 times. That is more Gemini calls, so it needs your OK.
2. Save this work in git (a commit), if you want. I'll only do that when you ask.
