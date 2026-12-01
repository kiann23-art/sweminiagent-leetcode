# Hard2 report: two new one-line fixes on the 5 Medium puzzles

Date: 2026-12-01. Script: `python -B run_batch.py hard2`. Raw results: `runs/hard2/results.jsonl`. Console output: `runs/hard2_batch_console.txt`. Design: `docs/decisions.md` items 39 to 52, written before any run.

## Summary (5 lines)

1. All 30 new runs finished (11:56 to 12:07 UTC). No stop guard went off, and no batch-level retries were needed.
2. As graded, both new versions passed **12 of 15**. Baseline passed 10 and improved passed 11.
3. Counting the pow side check, fixtests passed **15 of 15** and suggested passed **14 of 15**. A gap of 1 is noise.
4. The "leftover test lines" failure did not happen in any new run (0 of 30). It happened 2 times in the old 30 runs.
5. The 403 errors you saw in AI Studio are **not** in any saved run file. I could not find where they came from.

## 1. What I ran

The same 5 Medium puzzles, model, 15-lap cap and settings as the harder test. Each new version is the **baseline** text plus ONE line:

- **fixtests (A):** `- solution.py must contain only the import-free class Solution (plus any helper code the answer needs). Put any test code in a separate file (for example test_solution.py), never in solution.py.`
- **suggested (B):** `- Also test a few small cases you make up yourself, and keep solution.py free of test code.` This is copied word for word from `docs/harder-test-report.md`.

3 runs per puzzle per version, in the order A, B, A, B and so on. Baseline and improved were NOT run again. Their numbers come from `runs/hard/`.

## 2. Results (4 versions)

"As graded" is the official score: the grader's own `GRADER RESULT ... passed=` line. The "pow side check" column is extra. It also counts answers that only failed because of the grader's `pow` problem AND then passed the same grader with Python's normal `pow` put back. It does not change the official score.

| Version | Passed as graded | Passed counting pow side check | Average laps | Hit 15-lap cap |
|---|---|---|---|---|
| baseline (old runs) | 10 / 15 | 12 / 15 | 4.2 | 0 |
| improved (old runs) | 11 / 15 | 13 / 15 | 3.4 | 0 |
| **fixtests (A, new)** | **12 / 15** | **15 / 15** | 5.0 | 0 |
| **suggested (B, new)** | **12 / 15** | **14 / 15** | 4.7 | 0 |

The most laps in any new run was 8. Every new run ended by itself (`Submitted`).

Per puzzle (new runs, passed as graded):

| Puzzle | fixtests | suggested |
|---|---|---|
| shortest-distance-after-road-addition-queries-i | 3 / 3 | 2 / 3 |
| number-of-subsequences-with-odd-sum | 0 / 3 | 1 / 3 |
| count-the-number-of-good-nodes | 3 / 3 | 3 / 3 |
| construct-string-with-minimum-cost-easy | 3 / 3 | 3 / 3 |
| find-the-power-of-k-size-subarrays-i | 3 / 3 | 3 / 3 |

Grader lines for every new failure, quoted from `runs/hard2_batch_console.txt`:

```
odd-sum fixtests r1, r2, r3:     passed=False result='failed: pow expected 2 arguments, got 3'
   pow side check (each):        passed=True result='passed'
odd-sum suggested r1, r3:        passed=False result='failed: pow expected 2 arguments, got 3'
   pow side check (each):        passed=True result='passed'
shortest-distance suggested r2:  passed=False result='timed out'
```

## 3. Failures sorted by kind

| Kind | baseline (old) | improved (old) | fixtests (new) | suggested (new) |
|---|---|---|---|---|
| Wrong idea | 2 | 1 | 0 | 1 |
| Grader pow problem | 2 | 2 | 3 | 2 |
| Leftover test lines | 1 | 1 | 0 | 0 |
| Other | 0 | 0 | 0 | 0 |
| **Total failures** | **5** | **4** | **3** | **3** |

(Old counts come from `docs/harder-test-report.md`. Improved odd-sum r3 had BOTH test lines and pow. The grader hit the test lines first, so it counts as "leftover test lines". Baseline's 2 pow failures and improved's 2 are the ones fixed in that report's side check.)

**The new "wrong idea" (suggested, shortest-distance r2).** The grader said `timed out`. The agent used the same wrong shortcut as in the harder test: it assumes new roads never cross. Here the shortcut also wipes out skipped cities by setting their "next city" to 0. When a later road starts from a wiped city, the path points back to city 0 and loops forever. I checked on a tiny case. With 5 cities and roads 0→2 then 2→4 (no crossing), it gives the right `[3, 2]`. With roads 0→3 then 2→4 (crossing), it was **still running after 3 seconds**. The right answer is `[2, 2]`. So "timed out" here means an endless loop, not slow code. The made-up tests in this run did not include a crossing case.

**The pow failures** are the same grader quirk as before. The grader adds `from math import *` before the answer, and that breaks Python's normal 3-input `pow(2, n, MOD)`. Every pow answer passed once `pow` was put back.

**Leftover test lines: gone.** No new `solution.py` contains `print(`, `assert` or `if __name__`. Also, 11 of 15 fixtests runs left a separate test file in the work folder, versus 4 of 15 suggested runs. So the fixtests agent did what its rule asked.

## 4. Did A or B do better?

**The same, as far as this test can tell.** Both passed 12 of 15 as graded. With the pow side check, A got 15 and B got 14, a gap of 1 run, which is noise. 15 runs per version is a small, noisy sample. If we ran it again, the numbers could easily move by 1 or 2.

Compared with the old versions, both new ones scored a bit higher (12 vs 10 and 11). That is still only 1 or 2 runs, so I am **not** claiming a real gain. Two things look more solid than the score:

- **The leftover-test-lines failure went away** in all 30 new runs (it was 2 of 30 before). Both new lines speak to it directly. That fits, but the old count was only 2, so this is a hint, not proof.
- **The pow problem is still the biggest single cause of failure** (5 of the 6 new failures). No prompt line fixed it, because the agent's own tests can't see it. The grader adds `from math import *` and the agent's folder doesn't.

The new versions used a few more laps (5.0 and 4.7 vs 3.4 to 4.2). That fits "write a separate test file" and "test made-up cases", since both take extra steps.

## 5. The 403 errors in your AI Studio page

**I could not find them in any saved run file.**

- I searched all 636 text files under `runs/` (old and new) for `403`, `Forbidden`, `PERMISSION_DENIED`, `leaked`, `API key not valid` and `API_KEY_INVALID`.
- Every "403" I found is only digits inside something else: 24 inside long random message IDs, and 6 inside numbers like `0.0040341000000000005` (a cost estimate) or `1796126471.4030526` (a clock time).
- There was no 403 error message and no key-problem message. All 30 new runs got normal answers from Gemini. The only error codes in the new logs are 3 short per-minute **429**s ("too many requests per minute") in 2 runs. mini waited and went on, and neither run's result was changed by it.

So the 403s probably did not come from these runs, or if they did, mini did not save them. I can't tell which from here. To help match them up, here are the times our runs talked to Gemini (UTC):

- Easy test: 2026-11-30, about 18:10 to 18:18
- Harder test: 2026-12-01, 11:39 to 11:49
- Hard2 test: 2026-12-01, 11:56 to 12:07

If the 403 times are outside these windows, something else used the key or the project (for example, another app, or the AI Studio page itself). I did not open the `.env` file or print any key.

## 6. What was NOT verified

- **Small sample.** 15 runs per version, one model, one day. No statistics test.
- **The old and new runs were done at different times** (about 15 minutes apart, on the same day). Gemini could act a little differently from one hour to the next.
- **The pow side check is a diagnosis**, not an official result.
- **The endless-loop claim** comes from my own tiny test with a 3-second limit, not from the grader. The grader only said `timed out`.
- **I did not read all 30 new records in full.** I read the failures and checked every `solution.py` for test code.
- **I did not check whether the "suggested" runs really made up their own test cases.** I only know all 30 runs ran Python.
- **The 403s:** I can only see saved run files, not your Google account or any other app.
- **Billing:** I did not check Google billing. mini's estimate for the 30 new runs adds up to about $0.18, and you told me to ignore that number. No billing, payment, upgrade, per-day quota or key-problem message showed up (the guard checked each run).
- **Dataset folder:** the old cache file there was deleted earlier with your OK (decision 38). This test made no new one. All runs used `-B` and `PYTHONDONTWRITEBYTECODE=1`, and the folder `eval_lcd/__pycache__` does not exist now.

## 7. Key scan of new run files

I scanned all **277 new files** (`runs/hard2/` plus `runs/hard2_batch_console.txt`):
- `AIza` or `sk-` text: **0 files**.
- `KEY=` / `TOKEN=` / `SECRET=` with a value: **0 hits**.
- `GEMINI_API_KEY` and `GOOGLE_API_KEY` appear 30 times each, **always with an empty value** (our "hide the key" setting).
- Long random-looking strings: only in Gemini's own fields (`id`, `tool_call_id`, `thought_signature`, `thought_signatures`). None are in any other file.

**Result: no key-like text found.** No key was printed.
