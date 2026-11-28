# Reproducibility Notes

This document describes the reproducibility principles used in the pipeline. It states the practices at the level of principles only; no real parameter values, file paths, or runnable configuration are provided here.


![Data lineage per stage](../assets/data-traceability.svg)

## Version Records

- Every processing stage records the version of its inputs, its own parameters, and its outputs.
- Each stage's output can be traced back to the exact upstream version that produced it, so any exported dataset carries a complete lineage.
- When a stage's logic or parameters change, its version identifier changes, and previously exported datasets remain associated with the stage versions that produced them.

## Parameter Configuration

- All parameters that affect results (chunk boundaries, screening thresholds, QC criteria, output formats) are captured as explicit configuration rather than scattered constants.
- Configuration is versioned together with the stage that consumes it.
- A configuration change is treated the same as a code change: it produces a new stage version and invalidates prior cached results for affected stages.

## Error Logging

- Every failure (validation failure, processing error, QC rejection) is logged with the stage, the affected records, and the reason.
- Failures never silently remove records: a record that fails a stage is reported with its reason, and the count of failures at each stage can be reported end-to-end.
- Logs are append-only during a run so that an interrupted run leaves a complete, readable history.

## Rerun Strategy

- Every stage persists its intermediate state; a rerun continues from the last completed checkpoint rather than starting over.
- Reruns are deterministic given the same inputs, configuration, and stage versions: completed work is never repeated, and partial chunks are detected and finished.
- After any change to a stage's logic or configuration, only the affected stages (and their downstream dependents) are rerun.

## Quality Control Principles

- QC is staged: inputs, intermediate products, and outputs are each screened separately, with explicit criteria per stage.
- Screening criteria are fixed before running and are reported together with pass/fail counts, so the effect of every stage on the data count is auditable.
- No analysis consumes data that has not passed the preceding QC stage.
- QC rejection reasons are recorded per record, not only in aggregate.
