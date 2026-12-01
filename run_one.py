"""Solve ONE LeetCode puzzle with mini-swe-agent, then grade it.

Usage:  python run_one.py <task_id> [baseline|improved]

Steps:
  1. Load the puzzle from the dataset (.gz read in memory).
  2. Make an empty work folder: runs/<task_id>/work/
  3. Run mini (the agent) inside that folder. It must write solution.py there.
  4. Read solution.py (the answer).
  5. Wrap it for the grader and grade it (see grade.py). Print PASS or FAIL.
"""
import json
import os
import subprocess
import sys
import time

from grade import grade, load_problem

MODEL = "gemini/gemini-3.5-flash-lite"
HERE = os.path.dirname(os.path.abspath(__file__))
MINI_DEFAULT_CONFIG = "mini.yaml"           # mini's own built-in config
EXTRA_CONFIG = os.path.join(HERE, "lcd_agent.yaml")
MAX_TRIES = 3                               # stop after 3 "too busy" (503) errors in a row
WAIT_SECONDS = [0, 60, 120]                 # wait before try 1, 2, 3

TASK_TEMPLATE = """Solve this LeetCode problem in Python 3.

{query}

Rules:
- Work only inside the current directory. Do not read or change files anywhere else.
- Write your complete answer to the file `solution.py` in the current directory.
  It must contain the full `class Solution` with the exact method signature from the starter code.
- The grader already provides `from typing import *` and the common standard-library imports.
- You may write and run small tests to check your answer.
- When solution.py is final, finish.
{extra}"""

# The ONE change for the "improved" variant (decided before any run):
IMPROVED_EXTRA = ("- Before you finish, run your Solution on EVERY example in the problem statement\n"
                  "  and check that each output equals the expected output. Fix it if any differ.\n")
EXTRAS = {"baseline": "", "improved": IMPROVED_EXTRA}


def run_agent(task_text, work_dir, traj_path):
    """Run mini once. Returns (exit_status, api_calls, cost, log_text)."""
    cmd = [
        "mini",
        "-m", MODEL,
        "-y",                        # yolo: no confirmation per command
        "--exit-immediately",        # do not ask "are you sure?" at the end
        "-c", MINI_DEFAULT_CONFIG,
        "-c", EXTRA_CONFIG,
        "-c", f"environment.cwd={work_dir}",
        "-o", traj_path,
        "-t", task_text,
    ]
    env = os.environ | {"PYTHONDONTWRITEBYTECODE": "1"}
    proc = subprocess.run(cmd, cwd=work_dir, env=env, capture_output=True, text=True,
                          stdin=subprocess.DEVNULL, timeout=1800)
    log = proc.stdout + "\n" + proc.stderr
    exit_status, api_calls, cost = "no-trajectory", 0, 0.0
    if os.path.exists(traj_path):
        with open(traj_path, encoding="utf-8") as f:
            info = json.load(f).get("info", {})
        exit_status = info.get("exit_status", "")
        api_calls = info.get("model_stats", {}).get("api_calls", 0)
        cost = info.get("model_stats", {}).get("instance_cost", 0.0)
    return exit_status, api_calls, cost, log


def main(task_id, variant="baseline"):
    problem = load_problem(task_id)
    run_dir = os.path.join(HERE, "runs", variant, task_id)
    work_dir = os.path.join(run_dir, "work")
    traj_path = os.path.join(run_dir, "trajectory.json")

    if os.path.exists(run_dir):
        raise SystemExit(f"{run_dir} already exists. Move or rename it first (this script never deletes).")

    for attempt in range(MAX_TRIES):
        if WAIT_SECONDS[attempt]:
            print(f"Waiting {WAIT_SECONDS[attempt]}s before retry...")
            time.sleep(WAIT_SECONDS[attempt])
        if os.path.exists(run_dir):
            os.rename(run_dir, f"{run_dir}-busy-try{attempt}")   # keep the failed try, do not delete
        os.makedirs(work_dir)
        print(f"[{task_id}] agent try {attempt + 1}/{MAX_TRIES} ...", flush=True)
        task_text = TASK_TEMPLATE.format(query=problem["query"], extra=EXTRAS[variant])
        with open(os.path.join(run_dir, "task_sent.txt"), "w", encoding="utf-8") as f:
            f.write(task_text)
        exit_status, api_calls, cost, log = run_agent(task_text, work_dir, traj_path)
        with open(os.path.join(run_dir, "mini_log.txt"), "w", encoding="utf-8") as f:
            f.write(log)
        busy = any(w in log for w in ("503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED", "RateLimit", "overloaded"))
        if busy and not os.path.exists(os.path.join(work_dir, "solution.py")):
            print(f"[{task_id}] Gemini said busy/limit (503 or 429).")
            continue
        break
    else:
        print(f"[{task_id}] STOP: Gemini busy {MAX_TRIES} times in a row.")
        sys.exit(2)

    print(f"[{task_id}] agent exit_status={exit_status} laps={api_calls} cost={cost}")
    answer_path = os.path.join(work_dir, "solution.py")
    if not os.path.exists(answer_path):
        print(f"[{task_id}] FAIL: agent wrote no solution.py")
        summary = {"task_id": task_id, "passed": False, "result": "no solution.py",
                   "laps": api_calls, "cost": cost, "exit_status": exit_status, "variant": variant}
    else:
        with open(answer_path, encoding="utf-8") as f:
            result = grade(task_id, f.read(), run_dir)
        print(f"[{task_id}] {'PASS' if result['passed'] else 'FAIL'}")
        summary = {"task_id": task_id, "passed": result["passed"], "result": result["result"],
                   "laps": api_calls, "cost": cost, "exit_status": exit_status, "variant": variant}
    with open(os.path.join(run_dir, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and sys.argv[2] not in EXTRAS):
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
