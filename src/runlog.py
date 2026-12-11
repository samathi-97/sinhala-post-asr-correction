"""Shared run outputs (JSONL, one line per utterance) and the experiment log (CSV, one line per run)."""
import csv
import datetime
import json
import os

LOG_PATH = "experiments/log.csv"
LOG_FIELDS = ["date", "run_id", "notebook", "stage", "model", "split", "n_utts",
              "settings", "wer", "cer", "mean_time_s", "gpu", "git_commit", "notes"]


def new_run_id(stage: str, split: str) -> str:
    """e.g. asr_dev_20261211-1432"""
    return f"{stage}_{split}_{datetime.datetime.now():%Y%m%d-%H%M}"


def write_jsonl(path: str, records) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def append_jsonl(path: str, record) -> None:
    """For long runs: append after every utterance so a crash loses nothing."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_jsonl(path: str) -> list:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def done_ids(path: str) -> set:
    """Utterance IDs already in a JSONL file, for resuming an interrupted run."""
    return {r["utt_id"] for r in read_jsonl(path)} if os.path.exists(path) else set()


def log_run(**fields) -> None:
    unknown = set(fields) - set(LOG_FIELDS)
    assert not unknown, f"unknown log fields: {unknown}"
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    new = not os.path.exists(LOG_PATH)
    fields.setdefault("date", f"{datetime.datetime.now():%Y-%m-%d %H:%M}")
    if isinstance(fields.get("settings"), dict):
        fields["settings"] = json.dumps(fields["settings"], ensure_ascii=False, sort_keys=True)
    with open(LOG_PATH, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        if new:
            w.writeheader()
        w.writerow(fields)
