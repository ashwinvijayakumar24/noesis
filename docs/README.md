# Documentation index

New here? Read the [write-up](WRITEUP.md) first. It tells the whole story in about
ten minutes and links to the evidence for each claim.

## Overview

| Document | What it is |
|---|---|
| [Write-up](WRITEUP.md) | The product, the pipeline, what the evaluation work found, and what I would do differently |
| [Data sources](DATA_SOURCES.md) | Where the bundled papers, reviews and labels came from, and their licenses |

## Measurements

| Document | What it is |
|---|---|
| [Benchmark board](BENCHMARKS.md) | Every recorded number with its sample size. Generated; do not edit |
| [Measurements](MEASUREMENTS.md) | How the retrieval, cost, caching and latency numbers were produced |
| [End-to-end latency](../scripts/eval/E2E_LATENCY.md) | Upload to finished report, stage by stage |
| [Double PDF parse](../scripts/eval/E2E_DOUBLEPARSE.md) | The duplicate work, the fix, and why the total gain could not be measured |
| [Checkpoint and resume](../scripts/eval/CHECKPOINT_RESUME.md) | Killing a run and restarting it from where it stopped |
| [Model cascade](../scripts/eval/CASCADE.md) | Which steps can use a cheaper model |
| [Panel scoping](../scripts/eval/PANEL_SCOPING.md) | Giving each reviewer only part of the paper. A negative result |

## Evaluation quality

| Document | What it is |
|---|---|
| [Matcher calibration](../scripts/eval/ceiling/CALIBRATION.md) | Choosing the similarity threshold from labelled pairs |
| [Review ceiling](../scripts/eval/ceiling/CEILING.md) | How many human review comments an automated reviewer could match |
| [Label rubric](gate_rubric.md) | The rules for judging whether an analysis is degraded, written before labelling |
| [Evaluation guide](EVAL_GUIDE.md) | How to run the harness, and what CI checks |

## Retrieval

| Document | What it is |
|---|---|
| [Reranking](../scripts/eval/retrieval/RERANK.md) | The reranker that never ran, and what a working one is worth |
| [First-stage recall](../scripts/eval/retrieval/FIRSTSTAGE.md) | Why fetching more candidates does not help |
| [Embedding width](../scripts/eval/retrieval/EMBEDDING.md) | Storing full-size vectors. A negative result |
| [Chunk ceiling](../scripts/eval/retrieval/CHUNK_CEILING.md) | A cost limit that exceeded itself |
| [Contentless queries](../scripts/eval/retrieval/CONTENTLESS.md) | Queries that carry too little meaning to search with |

## Infrastructure and history

| Document | What it is |
|---|---|
| [Kubernetes](K8S.md) | Running the backend on a local cluster, with failure and autoscaling tests |
| [Compose profiles](../infra/README-profiles.md) | Running the services locally within an 8 GB Docker limit |
| [Engineering log](ENGINEERING_LOG.md) | The running record, including corrections and withdrawn claims. Long and unpolished |
