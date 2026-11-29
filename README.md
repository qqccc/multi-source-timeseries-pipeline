# Remote Sensing Recovery Pipeline

An ongoing research and data-engineering project for reproducible analysis of global forest wind/fire disturbance. This repository documents the pipeline design and engineering practices; it does not contain source data, raw imagery, or result datasets.

## Overview

The project processes long time-series remote-sensing data to support disturbance analysis over forested pixels. Work began during a summer 2026 internship as an AI Algorithm and Data Engineering Intern (June-August 2026), where the author progressively designed and built the data-processing pipeline, and the project has continued after the internship.

This is not a published or submitted paper. The repository describes engineering work only.

## Data Scale and Curation

- Initial download scale: **1,956,756 pixels × 594 time steps**.
- Through step-by-step quality control, filtering, and analysis-usability assessment, the final high-quality analysis set is **733,653 pixels**.
- The reduction from the initial download to the analysis set reflects deliberate, documented curation rather than a single filtering step.

![Data curation result](assets/data-curation-result.svg)

This reduction reflects documented curation for analysis readiness; it is not presented as a runtime, monetary-savings, or model-performance claim.

## Pipeline Design

The pipeline was built and advanced step by step, with engineering focus on:

- **Chunked processing**: large spatial extents are split into manageable chunks so that multi-year, multi-pixel series fit within machine limits.
- **Checkpoint / resume**: every stage can be interrupted and resumed; intermediate state is persisted so that reruns do not repeat completed work.
- **Quality control**: staged validation of inputs, intermediate products, and outputs, with explicit screening criteria.
- **Reproducible experimental workflows**: fixed parameter sets, logged runs, and re-runnable steps.
- **Data filtering and screening**: documented, auditable criteria for which pixels enter the final analysis set.

![Pipeline stages overview](assets/pipeline-overview.svg)

## Reproducibility Principles

- Each processing stage records its inputs, parameters, and outputs.
- Reruns start from the last completed checkpoint instead of from scratch.
- Screening and QC steps are explicit and separated, so that the effect of each stage on the data count can be reported.
- No analysis is run on data that has not passed the preceding QC stage.

![Data lineage per stage](assets/data-traceability.svg)

## Status and Data-access Boundaries

- Status: ongoing research / data-engineering project.
- No source code is published in this repository; this is a documentation-only portfolio repository.
- No raw remote-sensing data, derived result datasets, credentials, private configuration, or absolute local paths are included.
- No publication, submission, author-order, or research-conclusion claims are made here.
