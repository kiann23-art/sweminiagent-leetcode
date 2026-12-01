# Decisions

Choices I made while you were away, and why.

1. **Grader: `grade.py` instead of the bare `eval_lcd` command.** `eval_lcd` demands answers for all 228 puzzles, and it unzips a file into the read-only dataset folder. `grade.py` calls eval_lcd's own grading function (`evaluate_functional_correctness`) and its cleanup step (`code_extract`) on a one-puzzle list kept in this repo.
2. **Dataset version: v0.3.1, test split.** That is the newest version, and it contains `snake-in-matrix`.
3. **Confirmation off (`--yolo`)**: you approved this. Safety limits: an empty work folder per puzzle, a 15-lap cap, a $1 cost cap, a 30 s limit per command, and API key variables blanked for the model's commands.
4. **The 5 easy puzzles:** `snake-in-matrix` plus the next 4 Easy puzzles by question number (3258, 3264, 3270, 3274). I did not hand-pick them, so I could not pick "nice" ones.
5. **Run budget:** the Checkpoint 2 test run on `snake-in-matrix` also counts as baseline puzzle #1. That keeps the total at 10 Gemini runs (5 baseline + 5 improved).
6. **No deleting:** `run_one.py` never deletes. If a run folder exists, it stops. On a busy-retry, it renames the old try.
7. **Run folders:** baseline goes to `runs/baseline/<task_id>/`, improved goes to `runs/improved/<task_id>/`.
8. **Retries on 429/503:** up to 3 tries, with waits of 0 s, 60 s, then 120 s. If all 3 fail, stop calling Gemini.
9. **Cost rule:** after each run, I read the cost from the trajectory. If it is above $0.00, I stop all Gemini runs.
10. **The improvement (picked before any run):** one added line in the task text: "Before you finish, run your Solution on EVERY example in the problem statement and check that each output equals the expected output. Fix it if any differ." Everything else stays the same. It is in `run_one.py` as `IMPROVED_EXTRA`.
11. **STOPPED Gemini after run 1 of 10.** The very first run reported `cost=0.0026316` (mini's `instance_cost`). Your rule says to stop if any cost is above $0.00. I followed it, even though this is probably a price-list *estimate*, not a real charge. Runs used: **1 of 10**. Baseline puzzles 2 to 5 and all 5 improved runs were skipped.
12. **How to undo the stop, if you want:** check your Google AI Studio billing page. If you see no charge and want to go on, tell me to treat mini's cost number as an estimate, not a bill. I did not change any cost setting to hide the number.
13. **Key scan:** I searched `runs/`, `docs/` and the scripts for key-shaped text. Nothing was found. `trajectory.json` contains the words `GEMINI_API_KEY` and `GOOGLE_API_KEY`, but only as our blanking settings, with value length 0.
14. **Leftover in the dataset folder:** `eval_lcd/__pycache__/` was made by Python when it imported the grader in Checkpoint 1. I did not delete it, because deleting needs your OK.
15. **Runs resumed (2026-11-30):** you checked Google AI Studio billing, saw **$0**, and said to go on. From here, mini's `cost` number is treated as a price-list *estimate*, not a charge. I still record it for every run.
16. **Cleanup (approved):** I deleted `__pycache__/` in this repo (one file, `two_sum.cpython-314.pyc`) and `/workspaces/LeetCodeDataset/eval_lcd/__pycache__/` (4 `.pyc` files my grader import made). I added `.gitignore` with `__pycache__/` and `*.pyc`. `runs/` stays in git, as evidence.
17. **Run budget used: 10 of 10** (5 baseline + 5 improved). No 429/503 errors, so no retries were needed. All 10 passed. I made no more Gemini calls after that.
18. **No real failure to study:** all agent runs passed. So the "one failure" in the final report is the wrong answer I planted on purpose in Checkpoint 1, and it is labeled that way.
