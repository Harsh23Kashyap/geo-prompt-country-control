"""Run the sealed scripts/run_eval.py once and keep a gzip receipt of the call; writes results/extension-run.json."""
import datetime
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

RUN = sys.argv[1] if len(sys.argv) > 1 else "eval-1"
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
CMD = [PY, os.path.join(PKG, "scripts", "run_eval.py"), "--run-name", RUN]


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def main():
    os.makedirs(os.path.join(PKG, "results", "receipts"), exist_ok=True)
    receipt_path = os.path.join(PKG, "results", "receipts", f"{RUN}.json.gz")
    started = now()
    inputs = [os.path.join(PKG, p) for p in json.load(open(os.path.join(PKG, "results", "freeze.json")))["files"]]
    rec = integrity.run_with_receipt(CMD, receipt_path, cwd=PKG, timeout=4 * 3600, inputs=inputs)
    finished = now()
    run_dir = os.path.join("results", RUN)
    outputs = [os.path.join(run_dir, f) for f in ("summary.json", "predictions.jsonl", "progress.jsonl")
               if os.path.exists(os.path.join(PKG, run_dir, f))]
    outputs.append(os.path.relpath(receipt_path, PKG))
    record = {"ran": True, "command": " ".join(CMD), "started": started, "finished": finished,
              "exit_code": rec["returncode"], "timed_out": rec["timed_out"], "outputs": outputs, "receipts": 1}
    if rec["returncode"] != 0:
        record["failure_kept"] = os.path.relpath(receipt_path, PKG)
    with integrity.open_new(os.path.join(PKG, "results", f"extension-run-{RUN}.json")) as f:
        json.dump(record, f, indent=1)
    print(json.dumps(record, indent=1))
    print("STDOUT tail:", rec["stdout"][-2000:])
    print("STDERR tail:", rec["stderr"][-3000:])


if __name__ == "__main__":
    main()
