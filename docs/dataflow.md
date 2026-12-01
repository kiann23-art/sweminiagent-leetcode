# Data flow

How the data changes at each step. (`run_one.py` does steps 1 to 5.)

```
 DATASET (read-only)
 /workspaces/LeetCodeDataset/data/LeetCodeDataset-v0.3.1-test.jsonl.gz
 228 puzzles, one JSON record per line, zipped
        |
        |  1. grade.load_problem(task_id)
        |     unzip in memory, pick the line whose task_id matches
        v
 ONE PUZZLE RECORD (a Python dict)
 { task_id, difficulty, query, starter_code,
   prompt (imports), test (hidden asserts), entry_point }
        |
        |  2. run_one.py puts `query` into a task message
        |     ("write full class Solution to solution.py")
        v
 TASK TEXT  ------------------------------->  mini (agent loop)
                                               |  lap: Gemini reads chat
                                               |       -> sends a bash command
                                               |       -> command runs in runs/<id>/work/
                                               |       -> output goes back to Gemini
                                               |  repeat (max 15 laps)
                                               v
                                   runs/<id>/work/solution.py   (the ANSWER: plain Python)
                                   runs/<id>/trajectory.json    (full record of every lap)
        |
        |  3. grade.grade(): code_extract(answer)  (same cleanup eval_lcd uses)
        v
 runs/<id>/problem.jsonl   1 line: the puzzle record   (the answer key)
 runs/<id>/preds.jsonl     1 line: {"task_id": ..., "completion": "<code>"}
        |
        |  4. evaluate_functional_correctness()   (eval_lcd's real grading function)
        |     builds:  prompt + completion + test + "check(Solution().method)"
        |     runs it in a separate process, 10 s time limit
        v
 runs/<id>/preds.jsonl_results.jsonl
   {"task_id": ..., "completion": ..., "result": "passed" | "failed: ..." | "timed out",
    "passed": true | false}
        |
        |  5. run_one.py
        v
 runs/<id>/summary.json   {task_id, passed, result, laps, exit_status}
 screen:  "[<id>] PASS"  or  "[<id>] FAIL"
```

Why not the plain `eval_lcd` command? It wants answers for all 228 puzzles at once,
and it unzips a file into the dataset folder. `grade.py` calls the same grading
function with a one-puzzle list instead.
