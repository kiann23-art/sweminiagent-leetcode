"""HARDER TEST: run the first 5 Medium puzzles, baseline vs improved, 3 times each.

Usage:  python -B run_batch.py

- Uses the same agent call, task text, extra line and grader as run_one.py / grade.py
  (imported, not copied), so the only difference between versions is IMPROVED_EXTRA.
- Order per puzzle: baseline r1, improved r1, baseline r2, improved r2, baseline r3, improved r3.
- Folders: runs/hard/<variant>/<task_id>-r<k>/  (never overwritten, never deleted).
- Stops the whole batch if Gemini stays busy (429/503) 3 tries in a row,
  or if mini's log mentions billing / payment / upgrade / quota.
- Writes one line per run to runs/hard/results.jsonl.
"""
import json
import os
import re
import sys
import time

from grade import grade, load_problem
from run_one import EXTRAS, HERE, MAX_TRIES, TASK_TEMPLATE, WAIT_SECONDS, run_agent

TASKS = [  # first 5 "Medium" in LeetCodeDataset-v0.3.1-test.jsonl.gz, file order
    "shortest-distance-after-road-addition-queries-i",
    "number-of-subsequences-with-odd-sum",
    "count-the-number-of-good-nodes",
    "construct-string-with-minimum-cost-easy",
    "find-the-power-of-k-size-subarrays-i",
]
VARIANTS = ["baseline", "improved"]
REPEATS = 3
MAX_RUNS = 30
STEP_LIMIT = 15
PAUSE_BETWEEN_RUNS = 10  # seconds, to stay gentle with the free per-minute limit

HARD_DIR = os.path.join(HERE, "runs", "hard")
RESULTS = os.path.join(HARD_DIR, "results.jsonl")
BUSY_WORDS = ("503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED", "RateLimit", "overloaded")
BILLING_RE = re.compile(r"billing|payment|upgrade|quota", re.IGNORECASE)
# Google's normal free-tier 429 text. It is handled by the retry rule, not the billing stop.
STANDARD_429_TEXT = [
    "You exceeded your current quota, please check your plan and billing details",
    "quotaDimensions", "QuotaFailure", "quotaMetric", "quotaId", "quotaValue",
    "rate-limits", "rate_limits", "Learn more about Gemini API quotas", "Quota exceeded for metric",
]
PER_DAY_RE = re.compile(r"PerDay", re.IGNORECASE)


def billing_problem(log):
    """Return a short reason if the log has billing-type text beyond the normal 429 text."""
    if PER_DAY_RE.search(log):
        return "a PER-DAY quota limit (waiting will not help)"
    cleaned = log
    for phrase in STANDARD_429_TEXT:
        cleaned = cleaned.replace(phrase, "")
    m = BILLING_RE.search(cleaned)
    return f"billing-type word {m.group(0)!r}" if m else None


class StopBatch(Exception):
    pass


def log_result(row):
    with open(RESULTS, "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")


def one_run(task_id, variant, k):
    run_dir = os.path.join(HARD_DIR, variant, f"{task_id}-r{k}")
    work_dir = os.path.join(run_dir, "work")
    traj_path = os.path.join(run_dir, "trajectory.json")
    if os.path.exists(run_dir):
        print(f"SKIP {run_dir} already exists (never overwrite).", flush=True)
        return None

    problem = load_problem(task_id)
    task_text = TASK_TEMPLATE.format(query=problem["query"], extra=EXTRAS[variant])
    for attempt in range(MAX_TRIES):
        if WAIT_SECONDS[attempt]:
            print(f"  waiting {WAIT_SECONDS[attempt]}s before retry...", flush=True)
            time.sleep(WAIT_SECONDS[attempt])
        if os.path.exists(run_dir):
            os.rename(run_dir, f"{run_dir}-busy-try{attempt}")  # keep it, do not delete
        os.makedirs(work_dir)
        with open(os.path.join(run_dir, "task_sent.txt"), "w", encoding="utf-8") as f:
            f.write(task_text)
        print(f"  agent try {attempt + 1}/{MAX_TRIES}", flush=True)
        exit_status, api_calls, cost, log = run_agent(task_text, work_dir, traj_path)
        with open(os.path.join(run_dir, "mini_log.txt"), "w", encoding="utf-8") as f:
            f.write(log)

        why = billing_problem(log)
        if why:
            raise StopBatch(f"{why} in {run_dir}/mini_log.txt")

        busy = any(w in log for w in BUSY_WORDS)
        if busy and not os.path.exists(os.path.join(work_dir, "solution.py")):
            print("  Gemini said busy/limit (429 or 503).", flush=True)
            continue
        break
    else:
        raise StopBatch(f"Gemini busy {MAX_TRIES} tries in a row on {task_id} {variant} r{k}")

    hit_cap = api_calls >= STEP_LIMIT or "limit" in str(exit_status).lower()
    answer_path = os.path.join(work_dir, "solution.py")
    if not os.path.exists(answer_path):
        passed, result = False, "no solution.py"
        print("  FAIL: agent wrote no solution.py", flush=True)
    else:
        with open(answer_path, encoding="utf-8") as f:
            g = grade(task_id, f.read(), run_dir)  # prints GRADER RESULT line
        passed, result = bool(g["passed"]), g["result"]
    row = {"task_id": task_id, "variant": variant, "repeat": k, "passed": passed,
           "result": result, "laps": api_calls, "hit_cap": hit_cap,
           "exit_status": exit_status, "cost_estimate": cost, "tries": attempt + 1}
    with open(os.path.join(run_dir, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(row, f, indent=2)
    log_result(row)
    print(f"  => {'PASS' if passed else 'FAIL'} laps={api_calls} cap={hit_cap} exit={exit_status}", flush=True)
    return row


def main():
    os.makedirs(HARD_DIR, exist_ok=True)
    plan = [(t, v, k) for t in TASKS for k in range(1, REPEATS + 1) for v in VARIANTS]
    assert len(plan) <= MAX_RUNS
    done = 0
    try:
        for n, (task_id, variant, k) in enumerate(plan, 1):
            print(f"[{n}/{len(plan)}] {task_id} {variant} r{k}", flush=True)
            if one_run(task_id, variant, k) is not None:
                done += 1
            if n < len(plan):
                time.sleep(PAUSE_BETWEEN_RUNS)
    except StopBatch as e:
        print(f"BATCH STOPPED: {e}", flush=True)
        log_result({"batch_stopped": str(e), "runs_finished": done})
        sys.exit(2)
    print(f"BATCH DONE: {done} runs finished.", flush=True)


if __name__ == "__main__":
    main()
