"""Grade ONE LeetCode answer with the real LeetCodeDataset grader.

Why not just call the `eval_lcd` command?
  1. eval_lcd demands an answer for EVERY puzzle in the split (228 in v0.3.1 test).
     Its code: assert len(completion_id) == len(problems), "Some problems are not attempted."
  2. On first use it unzips a file INTO /workspaces/LeetCodeDataset/data/ (we keep that folder read-only).

So this script uses the exact same grading pieces eval_lcd uses inside
(code_extract + evaluate_functional_correctness), but gives the grader a
one-puzzle problem file that lives in our repo.

Usage:  python grade.py <task_id> <answer_file.py> [out_dir]
"""
import gzip
import json
import os
import sys

from eval_lcd.data import code_extract, write_jsonl
from eval_lcd.evaluate import evaluate_functional_correctness

DATASET = "/workspaces/LeetCodeDataset/data/LeetCodeDataset-v0.3.1-test.jsonl.gz"


def load_problem(task_id, dataset=DATASET):
    """Read the .gz file in memory and return the one puzzle with this task_id."""
    with gzip.open(dataset, "rt", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if row["task_id"] == task_id:
                return row
    raise SystemExit(f"task_id {task_id!r} not found in {dataset}")


def grade(task_id, answer_text, out_dir):
    """Wrap the answer for the grader, run it, return the result dict."""
    os.makedirs(out_dir, exist_ok=True)
    problem = load_problem(task_id)

    # 1. One-puzzle problem file (the grader's "answer key").
    problem_file = os.path.join(out_dir, "problem.jsonl")
    write_jsonl(problem_file, [problem])

    # 2. Prediction file, same shape eval_lcd builds: task_id + completion.
    #    code_extract is the same cleanup eval_lcd applies to the raw text.
    sample_file = os.path.join(out_dir, "preds.jsonl")
    write_jsonl(sample_file, [{"task_id": task_id, "completion": code_extract(answer_text)}])

    # 3. The real grader. It writes preds.jsonl_results.jsonl next to preds.jsonl.
    pass_at_k = evaluate_functional_correctness(sample_file, problem_file, k=[1], timeout=10.0)
    print(pass_at_k)

    with open(sample_file + "_results.jsonl", encoding="utf-8") as f:
        result = json.loads(f.readline())
    print(f"GRADER RESULT: task_id={result['task_id']} passed={result['passed']} result={result['result']!r}")
    return result


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    tid, answer_path = sys.argv[1], sys.argv[2]
    out = sys.argv[3] if len(sys.argv) > 3 else os.path.join("runs", tid + "-manual")
    with open(answer_path, encoding="utf-8") as f:
        grade(tid, f.read(), out)
