# Pipeline Overview

This document describes the abstract stages of the data-engineering pipeline. It is a design description; the repository additionally carries a small teaching-grade skeleton (`pipeline.py` / `demo.py`, runnable via `python demo.py`) that demonstrates stage ordering, per-stage pass/fail counts, and checkpoint/resume on synthetic data. That skeleton is a toy illustration, not the production pipeline, and no real data, parameters, or production source code are published here.



![Pipeline stages overview](../assets/pipeline-overview.svg)

## Stages

1. **Data acquisition** — long time-series remote-sensing products for the study extent are downloaded in an organized, resumable manner. Each download records its source, extent, and completion state so that interrupted acquisitions can continue without re-downloading finished parts.

2. **Validation** — downloaded inputs are checked for completeness, nodata consistency, coordinate reference integrity, and expected temporal coverage. Files that fail validation are quarantined and reported rather than silently dropped.

3. **Chunked processing** — the spatial extent is divided into manageable chunks so that per-pixel time series can be processed within machine memory and runtime limits. Chunk boundaries and progress are recorded explicitly.

4. **Checkpoint / resume** — every stage persists its intermediate state. A rerun after interruption continues from the last completed checkpoint; completed work is never repeated, and partial chunks are detected and finished.

5. **Quality control (QC)** — staged screening of inputs, intermediate products, and outputs against explicit criteria. Each QC stage reports how many records pass and fail, so that the effect of every stage on the analysis set is auditable.

6. **Analysis-ready export** — only pixels that pass all preceding QC stages are exported in the analysis-ready form. The export step records the version of every upstream stage that produced it.

## Design Notes

- Stages are strictly ordered: no stage consumes the output of a later stage, and no analysis uses data that has not passed the preceding QC stage.
- Every stage is restartable; the pipeline as a whole is therefore restartable.
- The pipeline is designed so that the count of records at each stage can be reported end-to-end, from initial acquisition down to the final analysis set.
