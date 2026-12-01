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

## Harder test (2026-12-01) — design fixed BEFORE any run

19. **Goal:** see if the one extra line ("run every example before finishing") helps on puzzles that are not all easy.
20. **Puzzles:** the FIRST 5 with `difficulty == "Medium"` in `LeetCodeDataset-v0.3.1-test.jsonl.gz`, in file order (file rows 0, 2, 4, 7, 8). None of them is one of the earlier 5 Easy puzzles.
    1. `shortest-distance-after-road-addition-queries-i` (Q3243)
    2. `number-of-subsequences-with-odd-sum` (Q3247)
    3. `count-the-number-of-good-nodes` (Q3249)
    4. `construct-string-with-minimum-cost-easy` (Q3253). The name says "easy", but the dataset says Medium. I kept it, so I am not hand-picking.
    5. `find-the-power-of-k-size-subarrays-i` (Q3254)
21. **Versions:** baseline and improved. Same model (`gemini/gemini-3.5-flash-lite`), same 15-lap cap, same `lcd_agent.yaml`, same task text. The only difference is the `IMPROVED_EXTRA` line. `run_batch.py` imports these from `run_one.py`, so they cannot drift apart.
22. **Repeats and order:** 3 runs per puzzle per version, 30 runs in all, hard cap 30. Order per puzzle: B-r1, I-r1, B-r2, I-r2, B-r3, I-r3, then the next puzzle.
23. **Folders:** `runs/hard/<variant>/<task_id>-r<k>/`. If a folder already exists, the script skips that run and does not overwrite it. A busy retry renames the old try to `...-busy-try<n>`; nothing is ever deleted. `runs/baseline` and `runs/improved` are untouched.
24. **Retries:** on 429/503 with no `solution.py`, it tries up to 3 times with waits of 0 s, 60 s, then 120 s (same as `run_one.py`). If all 3 fail, the batch STOPS and the report uses the runs that finished.
25. **Pause between runs:** 10 s. This is my choice, to stay under the free per-minute limit. It does not change what the agent sees.
26. **Billing guard:** after each run, the script searches mini's log for "billing", "payment", "upgrade" or "quota". If it finds one, it stops ALL Gemini runs. This may stop the batch when it did not need to (a normal 429 message can say "quota"). That is fine: stopping by mistake costs nothing. Before the runs, I checked that none of the 5 puzzle texts contain these words.
27. **"Hit the cap" means:** `laps >= 15`, or mini's exit status says a limit was reached.
28. **Pass/fail comes only from the grader** (`grade.py` → `GRADER RESULT: ... passed=...`), saved per run in `summary.json` and `preds.jsonl_results.jsonl`.
29. **One run of the batch:** `python -B run_batch.py`, started once in the background. I did not poll it.
30. **My mistake, written down:** while checking where the grader lives, I ran `python3 -c "import eval_lcd"` without `-B`. That made `/workspaces/LeetCodeDataset/eval_lcd/__pycache__/__init__.cpython-314.pyc` (147 bytes, 2026-12-01 11:37:47 UTC) in the read-only dataset folder. I did not delete it (deleting needs your OK). It is a cache file Python rebuilds by itself, and it is safe to delete. All later Python calls use `-B` and `PYTHONDONTWRITEBYTECODE=1`.
31. **`.gitignore` now skips `runs/`** (your request in the git step). This replaces decision 16's "runs/ stays in git". The run files stay on disk.
32. **Fix to decision 17:** the earlier "improved" runs of `count-substrings-...` and `final-array-state-...` DID get Gemini 429 messages ("RequestsPerMinute...FreeTier"). mini retried on its own and both runs still passed. So decision 17's "No 429/503 errors" was wrong. I found this while testing the billing guard.
33. **Billing guard, refined (still before any hard run):** Google's normal per-minute 429 text says "check your plan and billing details". Your 429 rule (wait and retry) covers that, so the guard removes that standard text first. The batch STOPS ALL Gemini runs if any other "billing / payment / upgrade / quota" text is left, or if a **per-day** quota is hit (waiting will not help with that). I tested it: 0 false stops on the 10 old logs, and it catches the fake test messages "Billing account not enabled", "please upgrade to paid tier" and "...PerDay".
34. **Batch result:** 30 of 30 runs finished. No retries, no 429/503, and no billing stop.
35. **`pow` side check:** 4 odd-sum failures said `pow expected 2 arguments, got 3`. The grader's fixed imports include `from math import *`, which replaces Python's 3-input `pow`. I re-graded *copies* in the scratchpad with `from builtins import pow` added, and all 4 passed. The official table still counts them as FAIL. The note is only there to explain them.
36. **Kind A check:** to explain the 3 `shortest-distance` failures (the grader gave no message), I compared each answer against a simple full search on tiny made-up inputs and found a small case where it goes wrong. I ran this only on the answer files, with no Gemini calls.
37. **Not done on purpose:** no commit or push. And `eval_lcd/__pycache__/__init__.cpython-314.pyc` in the dataset folder (see item 30) is still there. It is safe to delete if you say so.
38. **Cleanup (approved 2026-12-01):** you said yes, so I deleted `/workspaces/LeetCodeDataset/eval_lcd/__pycache__/__init__.cpython-314.pyc` (147 bytes) and then the `__pycache__` folder, which was empty after that. Nothing else in the dataset folder was touched.

## Hard2 test (2026-12-01): design fixed BEFORE any run

39. **Phase 1 backup done first:** commit `ba55f8c` "Add harder-test batch runner and report", pushed to `origin/main`.
40. **Puzzles, model and cap:** the same 5 Medium puzzles as the harder test (items 20 and 21). Same model, same 15-lap cap, same `lcd_agent.yaml`, same task template from `run_one.py`. Baseline and improved are NOT rerun. Their numbers come from `runs/hard/`.
41. **Version A, "fixtests":** the baseline task text plus ONE added rule, word for word:
    `- solution.py must contain only the import-free class Solution (plus any helper code the answer needs). Put any test code in a separate file (for example test_solution.py), never in solution.py.`
42. **Version B, "suggested":** the baseline task text plus ONE added line, copied word for word from `docs/harder-test-report.md` section 4:
    `Also test a few small cases you make up yourself, and keep solution.py free of test code.`
    It is added as `- Also test a few small cases you make up yourself, and keep solution.py free of test code.` (the leading "- " matches the other rules). The line starts with "Also", as if it follows the improved line. I add it to the **baseline** text, NOT to the improved text. That way A and B each differ from baseline by exactly one line, and they can be compared fairly.
43. **Runs:** 3 per puzzle per version, so 5 × 2 × 3 = 30, with a hard cap of 30. Order per puzzle: A-r1, B-r1, A-r2, B-r2, A-r3, B-r3.
44. **Folders:** `runs/hard2/<variant>/<task_id>-r<k>/`. An existing folder is skipped, never overwritten. A busy retry renames the folder to `-busy-try<n>`. Nothing is deleted. `runs/hard/`, `runs/baseline/` and `runs/improved/` are not touched.
45. **Code:** `run_batch.py` gets a `hard2` option (`python -B run_batch.py hard2`). Without the option it behaves exactly as before. `run_one.py` is not changed.
46. **Official score:** same as before. `grade.py` is unchanged, and its `GRADER RESULT` line decides pass or fail.
47. **pow side check (separate column, not the official score):** this runs only when the official result text contains `pow expected`. The script copies `solution.py` to `<run>/powfix/solution.py` with `from builtins import pow` added as the first line, then grades it with the same `grade.py` into `<run>/powfix/`. Its result goes in `pow_fixed_passed`. For baseline and improved, the side check numbers come from the harder test report (12/15 and 13/15).
48. **Stop guards (checked after every run, and they stop ALL Gemini runs):**
    - Billing, payment, upgrade or quota words, after removing Google's normal per-minute 429 text. Same as item 33.
    - A per-day quota.
    - NEW: key or access problems. The patterns are `leaked`, `API key not valid`, `API_KEY_INVALID`, `PERMISSION_DENIED`, `"code": 403`, `status 403`, `403 Forbidden`, and `disabled`. A plain "403" is NOT used, because the old logs contain "403" only as digits inside Gemini's random tool-call IDs (I checked).
49. **429 or 503:** up to 3 tries, waiting 0 s, 60 s, then 120 s. If all 3 fail, the batch stops.
50. **Pause between runs:** 10 s, the same as the harder test.
51. **Failure kinds** (sorted by reading each failure after the runs):
    - "grader pow problem": the result says `pow expected`.
    - "leftover test lines": the result says `name ... is not defined`, or there is test code at the bottom of solution.py that crashes on import.
    - "wrong idea": a plain `failed:` where the logic gives wrong answers.
    - "other": anything else.
    If a run fits two kinds, I count the one the grader actually hit first.
52. **The 403 question:** before any run, I searched every saved run file for 403. The only hits are the digits "403" inside random tool-call IDs, in 3 trajectories. No 403 error message was found. More in the hard2 report.
53. **Hard2 result:** 30 of 30 runs finished, all on the first try, with no stop guard. Two runs got short per-minute 429s that mini handled itself, and neither changed a result.
54. **Failure sorting:** the `timed out` run (suggested, shortest-distance r2) counts as "wrong idea". A tiny test showed its shortcut loops forever when roads cross. The 5 `pow expected` failures count as "grader pow problem". All 5 passed the side check.
55. **403 search:** all 636 run text files were checked. No 403 or key-error message was found. Every "403" is just digits inside an ID, cost or clock number. I gave the run time windows in the report so you can match them with the AI Studio times.
56. **Phase 3 backup:** only code and docs, the same as Phase 1. `runs/` is ignored.
