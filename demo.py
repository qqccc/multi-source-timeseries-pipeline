"""Run the toy pipeline on synthetic data, twice, to show checkpointing.

All numbers below come from synthetic demo data, NOT the real project
dataset (whose figures, e.g. 1,956,756 x 594 -> 733,653, live only in
README.md and are never mixed with these).
"""
from __future__ import annotations

import shutil
from pathlib import Path

from pipeline import STAGES, CheckpointStore, run_pipeline

OUT = Path("outputs")
HEADER = "=== synthetic demo data, not the real dataset ==="


def run_once(label: str, stages: list) -> None:
    print(f"\n[{label}] {HEADER}")
    store = CheckpointStore(OUT)
    ctx = {"store": store, "artifacts": {}}
    arts = run_pipeline(stages, ctx, store)
    print(f"{'stage':<20}{'in':>6}{'pass':>6}{'fail':>6}  status")
    for st in stages:
        a = arts[st.name]
        status = "skipped (checkpoint)" if a.get("skipped") else "ran"
        print(f"{st.name:<20}{a['total_in']:>6}{a['pass']:>6}{a['fail']:>6}  {status}")


def main() -> None:
    shutil.rmtree(OUT, ignore_errors=True)  # start clean for the demo
    run_once("run 1: interrupted after 3 stages", STAGES[:3])
    run_once("run 2: rerun resumes from checkpoints", STAGES)
    print("\nRun 2 skipped the already-completed stages and reused their "
          "checkpoints; no completed work was repeated.")


if __name__ == "__main__":
    main()
