# Multi-Source Time-Series Pipeline

An ongoing data-engineering project for reproducible analysis of global disturbance events across long time-series raster products. This repository documents the pipeline design and engineering practices; it does not contain source data, raw imagery, or result datasets.

## Overview

The project processes long time-series raster products to support disturbance analysis over large pixel grids. Work began during a summer 2026 internship as an AI Algorithm and Data Engineering Intern (June-August 2026), where the author progressively designed and built the data-processing pipeline, and the project has continued after the internship.

Quick start (teaching-grade skeleton, synthetic data only): `python demo.py`.

This is not a published or submitted paper. The repository describes engineering work only.

## Data Scale and Curation

- Initial download scale: **1,956,756 pixels × 594 time steps**.
- Through step-by-step quality control, filtering, and analysis-usability assessment, the final high-quality analysis set is **733,653 pixels**.
- The reduction from the initial download to the analysis set reflects deliberate, documented curation rather than a single filtering step.

![Data curation result](assets/data-curation-result.svg)

The funnel summarizes what the curation did and what it produced: starting from 1,956,756 pixels across 594 time steps, staged validation, quality control, filtering, and analysis-usability assessment retained 733,653 pixels (37.49%) as the final analysis-ready set. Every stage in between reports its own pass/fail counts, so the narrowing is auditable rather than a single opaque filter. This reduction reflects documented curation for analysis readiness; it is not presented as a runtime, monetary-savings, or model-performance claim.

## Pipeline Design

The pipeline was built and advanced step by step, with engineering focus on:

- **Chunked processing**: large spatial extents are split into manageable chunks so that multi-year, multi-pixel series fit within machine limits.
- **Checkpoint / resume**: every stage can be interrupted and resumed; intermediate state is persisted so that reruns do not repeat completed work.
- **Quality control**: staged validation of inputs, intermediate products, and outputs, with explicit screening criteria.
- **Reproducible experimental workflows**: fixed parameter sets, logged runs, and re-runnable steps.
- **Data filtering and screening**: documented, auditable criteria for which pixels enter the final analysis set.

![Pipeline stages overview](assets/pipeline-overview.svg)

The stage diagram shows how the pipeline was actually run end-to-end: resumable acquisition feeds validation, validation feeds chunked processing, and checkpoints persist every stage's state so interrupted runs continue instead of restarting. The practical effect of this design is that multi-year processing could be stopped and resumed at any point without losing work, and the record count at each stage can be reported from acquisition down to export.

## Reproducibility Principles

- Each processing stage records its inputs, parameters, and outputs.
- Reruns start from the last completed checkpoint instead of from scratch.
- Screening and QC steps are explicit and separated, so that the effect of each stage on the data count can be reported.
- No analysis is run on data that has not passed the preceding QC stage.

![Data lineage per stage](assets/data-traceability.svg)

The lineage diagram captures the reproducibility guarantee behind the above: each stage records the upstream version it consumed, its own parameters, and its output version, so any exported dataset carries a complete lineage back to acquisition. The practical effect is that results can be reproduced or audited later without re-running the whole pipeline, and configuration changes are treated like code changes that invalidate only the affected downstream stages.

## Minimal Reference Skeleton

To make the documented promises checkable rather than merely asserted, the repository now includes a small teaching-grade skeleton:

- `pipeline.py` — a `Stage` abstract base class, a `CheckpointStore` that writes one JSON per completed stage under `outputs/checkpoints/`, and the six documented stages in strict order, each returning pass/fail counts.
- `demo.py` — runs the stages on **synthetic** pixel records and prints the per-stage pass/fail table, then resumes a second run from the checkpoints so already-completed stages are skipped instead of repeated.
- `tests/test_checkpoint_skip.py` — one test for the one load-bearing behavior: a completed stage is not re-run on rerun.

This skeleton is illustrative, not the research pipeline. It runs on randomly generated fake records, and its counts have no relationship to the real project numbers above (1,956,756 pixels × 594 time steps, 733,653 analysis-ready pixels, 37.49%). The real processing code, its configuration, and its data are not part of this repository.

## Status and Data-access Boundaries

- Status: ongoing research / data-engineering project.
- This repository is documentation-led. It carries only the teaching-grade skeleton described above, which demonstrates checkpoint/resume and per-stage pass/fail counting on synthetic data; the production processing code is not published here.
- No raw source data, derived result datasets, credentials, private configuration, or absolute local paths are included.
- No publication, submission, author-order, or research-conclusion claims are made here.
