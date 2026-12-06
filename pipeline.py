"""Minimal teaching-grade skeleton for the documented pipeline.

Runs entirely on synthetic data. This is NOT the research production
pipeline; it exists to demonstrate the two documented promises in code:
strict stage ordering with per-stage pass/fail counts, and checkpointed
stages that are skipped (not repeated) on rerun.
"""
from __future__ import annotations

import hashlib
import json
import random
from abc import ABC, abstractmethod
from pathlib import Path

SEED = 20261206


class Stage(ABC):
    """One ordered pipeline stage: run(ctx) returns an artifact dict."""
    name = "stage"
    params: dict = {}

    @abstractmethod
    def run(self, ctx: dict) -> dict: ...


class CheckpointStore:
    """Persist each completed stage to <root>/checkpoints/<stage>.json."""

    def __init__(self, root: str | Path = "outputs"):
        self.root = Path(root)
        self.dir = self.root / "checkpoints"
        self.dir.mkdir(parents=True, exist_ok=True)

    def load(self, stage: str) -> dict | None:
        p = self.dir / f"{stage}.json"
        if not p.exists():
            return None
        rec = json.loads(p.read_text(encoding="utf-8"))
        return rec["artifact"] if rec.get("completed") else None

    def save(self, stage: str, artifact: dict, params: dict, upstream: str) -> None:
        rec = {"stage": stage, "completed": True, "params": params,
               "upstream_digest": upstream, "artifact": artifact}
        (self.dir / f"{stage}.json").write_text(
            json.dumps(rec, indent=2), encoding="utf-8")


def digest(artifact: dict) -> str:
    key = {k: v for k, v in artifact.items() if k not in ("records", "skipped")}
    return hashlib.sha256(json.dumps(key, sort_keys=True).encode()).hexdigest()[:12]


def run_pipeline(stages: list[Stage], ctx: dict, store: CheckpointStore) -> dict:
    for i, st in enumerate(stages):
        done = store.load(st.name)
        if done is not None:
            done["skipped"] = True
            ctx["artifacts"][st.name] = done
            continue
        upstream = digest(ctx["artifacts"][stages[i - 1].name]) if i else f"seed-{SEED}"
        art = st.run(ctx)
        store.save(st.name, art, st.params, upstream)
        ctx["artifacts"][st.name] = art
    return ctx["artifacts"]


def make_synthetic_records(n: int = 200) -> list[dict]:
    rng = random.Random(SEED)
    recs = []
    for i in range(n):
        series = [round(rng.uniform(3.5, 6.0), 2) for _ in range(12)]
        for _ in range(rng.randint(0, 3)):  # random nodata holes
            series[rng.randrange(12)] = None
        recs.append({"pixel_id": f"SYN-PX-{i:06d}", "series": series})
    return recs


class Acquisition(Stage):
    name = "acquisition"
    params = {"synthetic": True, "n_records": 200, "seed": SEED}

    def run(self, ctx):
        recs = make_synthetic_records()
        return {"records": recs, "total_in": len(recs), "pass": len(recs), "fail": 0}


class Validation(Stage):
    name = "validation"
    params = {"rule": "drop records containing nodata"}

    def run(self, ctx):
        recs = ctx["artifacts"]["acquisition"]["records"]
        kept = [r for r in recs if None not in r["series"]]
        return {"records": kept, "total_in": len(recs),
                "pass": len(kept), "fail": len(recs) - len(kept)}


class ChunkedProcessing(Stage):
    name = "chunked_processing"
    params = {"chunk_size": 25}

    def run(self, ctx):
        recs = ctx["artifacts"]["validation"]["records"]
        size = self.params["chunk_size"]
        chunks = [recs[i:i + size] for i in range(0, len(recs), size)]
        for ch in chunks:
            for r in ch:
                r["mean"] = round(sum(r["series"]) / len(r["series"]), 3)
        return {"records": recs, "chunks": len(chunks), "total_in": len(recs),
                "pass": len(recs), "fail": 0}


class CheckpointResume(Stage):
    name = "checkpoint_resume"
    params = {"check": "upstream checkpoints present on disk"}

    def run(self, ctx):
        verified = len(list(ctx["store"].dir.glob("*.json")))
        recs = ctx["artifacts"]["chunked_processing"]["records"]
        return {"records": recs, "total_in": len(recs), "pass": len(recs),
                "fail": 0, "checkpoints_verified": verified}


class QualityControl(Stage):
    name = "qc"
    params = {"min_mean": 4.0, "max_spread": 2.0}

    def run(self, ctx):
        recs = ctx["artifacts"]["checkpoint_resume"]["records"]
        kept = [r for r in recs
                if r["mean"] >= self.params["min_mean"]
                and max(r["series"]) - min(r["series"]) <= self.params["max_spread"]]
        return {"records": kept, "total_in": len(recs),
                "pass": len(kept), "fail": len(recs) - len(kept)}


class AnalysisReadyExport(Stage):
    name = "export"
    params = {"format": "json"}

    def run(self, ctx):
        recs = ctx["artifacts"]["qc"]["records"]
        lineage = {s: digest(a) for s, a in ctx["artifacts"].items()}
        out = ctx["store"].root / "analysis_ready.json"
        out.write_text(json.dumps({"note": "synthetic demo output",
                                   "n": len(recs), "lineage": lineage}, indent=2),
                       encoding="utf-8")
        return {"records": recs, "total_in": len(recs), "pass": len(recs),
                "fail": 0, "lineage": lineage}


STAGES: list[Stage] = [Acquisition(), Validation(), ChunkedProcessing(),
                       CheckpointResume(), QualityControl(), AnalysisReadyExport()]
