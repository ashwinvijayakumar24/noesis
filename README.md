# Noesis

[![CI](https://github.com/ashwinvijayakumar24/noesis/actions/workflows/ci.yml/badge.svg)](https://github.com/ashwinvijayakumar24/noesis/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Status: paused](https://img.shields.io/badge/status-paused-lightgrey.svg)
![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)

Noesis reads an academic manuscript and critiques it the way a reviewer would. You upload a draft PDF; an 18-node LangGraph pipeline extracts its structure, claims and references, retrieves related work from a project corpus, checks citations against what the cited papers actually say, runs a panel of reviewer personas over the text, and returns a report of weaknesses, unsupported claims and coverage gaps. **It does not rewrite the draft.**

Noesis was built as a startup. It is now paused and open source, and this repo is
kept as a record of the engineering.

The companion repo [`reviewer-agent`](https://github.com/ashwinvijayakumar24/reviewer-agent) is an autonomous tool-calling agent built to do the same job, benchmarked head-to-head against this pipeline on identical labels. Both directions are published, including where each one loses.

## Status: paused, and open-sourced

**There is no running product.** The AWS backend and the database are shut down. `www.noesis.is` still serves a marketing page, behind the `VITE_FREEZE_MODE` flag (`services/frontend/src/config/site.ts`); every page that needs the backend redirects to a contact page. Do not clone this expecting a deployable service.

Three reasons it stopped, in the order they mattered:

**1. The market moved from both ends at once.** In June 2026 Anthropic released [Claude Science](https://www.anthropic.com/news/claude-science-ai-workbench) in beta. It includes a reviewer agent that checks citations and calculations, which overlaps with this pipeline's `citation_judge` and `draft_citation_verification` steps. Google's [AI co-scientist](https://deepmind.google/blog/co-scientist-a-multi-agent-ai-partner-to-accelerate-research/) has an agent that acts as a "virtual peer reviewer" of the hypotheses it generates. Smaller companies, [Reviewer3](https://reviewer3.com) among them, sell manuscript review directly.

**2. Trust in AI-assisted review fell while we were building for it.**

- **ICML 2026 desk-rejected 497 papers** because an author who was also a reviewer had broken a no-LLM policy they agreed to. In all, 795 reviews by 506 reviewers were flagged, using hidden instructions planted in the submission PDFs ([ICML, Mar 2026](https://blog.icml.cc/2026/03/18/on-violations-of-llm-review-policies/)).
- Pangram Labs estimates that **21% of about 70,000 ICLR 2026 reviews were fully AI-generated**, and that over half showed some AI involvement ([Pangram, Nov 2025](https://www.pangram.com/blog/pangram-predicts-21-of-iclr-reviews-are-ai-generated)). Pangram sells AI detection, so read that with its interest in view.
- In a Nature survey of 5,229 researchers, **more than 60% said using AI to write an initial review was not appropriate**, while 57% accepted using it to answer questions about a manuscript ([Nature, May 2025](https://www.nature.com/articles/d41586-025-01463-8)). Assist, never author: that is where a product like this has to live, and it is narrow.
- Conference rules differ. ICLR 2026 [requires disclosure](https://blog.iclr.cc/2025/08/26/policies-on-large-language-model-usage-at-iclr-2026/). CVPR 2026 [bars LLMs from writing reviews](https://cvpr.thecvf.com/Conferences/2026/ReviewerGuidelines). NeurIPS 2026 [bars them unless a paper is specifically approved](https://neurips.cc/Conferences/2026/MainTrackHandbook), partly for confidentiality, while running an [opt-in randomised study](https://neurips.cc/Conferences/2026/ai-reviewing-experiment) of LLM-assisted reviewing.

**3. Time.** I could not give this the continuous attention a product needs.

*My read, not a finding:* a small team does not out-execute frontier labs on a feature they now include in a larger product. And reviewer trust fell faster than tooling quality rose. From the outside, a tool that helps you write a better review is now hard to distinguish from one that writes the review for you. That is a positioning problem, and it is not solved by shipping a better model.

**It resumes if the opportunity and the time appear.** Until then it is open source: if the pipeline is useful to you, or you want to make it better, take it.

One irony worth recording: in a randomised ICLR 2025 study, **27% of reviewers who received LLM feedback updated their reviews** ([Nature Machine Intelligence, 2026](https://doi.org/10.1038/s42256-026-01188-x)). In the control group, 9.4% of reviews were updated. The premise worked. The trust didn't hold.

---

**Short on time?** Read the [results](#results), then [the bugs](#bugs-worth-reading-about).
**Want the full story?** Read the [write-up](docs/WRITEUP.md).

## Results

The most useful work here is the measurement. Building a proper evaluation showed
that several parts of the pipeline did not do what I believed. Samples are small,
written as *n*; see [what is not measured](#what-is-not-measured).

| What I built | What it did | Evidence |
|---|---|---|
| 18-step analysis pipeline | Median 213 s from upload to report (n=7 runs of one paper, $0.20 of model calls each). A later set of 4 runs took 118 s, because PDF parsing speed varies widely | [Latency](scripts/eval/E2E_LATENCY.md), [rerun](scripts/eval/E2E_DOUBLEPARSE.md) |
| Three reviewers in parallel | 1.48× faster graph, a 32.5% cut (n=20 per arm, simulated model delays). The most it could ever save is 52% | [Fan-out](docs/MEASUREMENTS.md#graph-latency-under-load) |
| Calibrated match threshold | The evaluation now keeps 84% of true matches, up from 20% (n=266 labelled pairs) | [Calibration](scripts/eval/ceiling/CALIBRATION.md) |
| Review-comment taxonomy | Only 76 of 212 human review comments describe a defect an automated reviewer could find | [Ceiling](scripts/eval/ceiling/CEILING.md) |
| Retrieval benchmark | Vector search finds 22% of relevant papers in its top ten (n=338 queries). The labels allow at most 52% | [Board](docs/BENCHMARKS.md#retrieval) |
| Cross-encoder reranking | 3.2% better recall@10, for 13.3 s more per query (n=338). Not worth it | [Reranking](scripts/eval/retrieval/RERANK.md) |
| Crash-safe resume | 27 of 27 killed runs resumed in a new process, using stand-in steps. Saves 88% of the cost if the crash comes after the reviewers, 31% on average | [Resume](scripts/eval/CHECKPOINT_RESUME.md) |
| Open-loop load testing | Showed that a standard closed-loop test understates the slowest 1% of requests by 8 to 10 times (simulated model delays) | [Load](docs/MEASUREMENTS.md#graph-latency-under-load) |

*Recall@10* is the share of relevant papers that appear in the top ten results. A
*closed-loop* test waits for one request to finish before sending the next, so it
slows down along with the system it is testing.

### The evaluation was hiding the pipeline's work

To score the pipeline, its findings are matched to comments from human reviewers. The
similarity cut-off for a possible match had never been calibrated, and it threw away
four in five true matches. Lowering it lets in more false candidates, which a later
step rejects.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/matcher_threshold_dark.svg">
  <img alt="Matcher filter on 266 hand-labelled pairs. True matches kept: 20% at 0.55, 84% at 0.44. Kept pairs that are true: 29% at 0.55, 21% at 0.44." src="docs/figures/matcher_threshold_light.svg">
</picture>

### Better ranking cannot fix retrieval

A strong reranker barely beats plain vector search. Even a perfect one, reordering the
same candidates, would stop at 0.298.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/retrieval_recall_dark.svg">
  <img alt="Recall at 10 over 338 queries. Keyword as first shipped 0.002, keyword with the query fixed 0.145, hybrid 0.204, vector search 0.220, vector plus cross-encoder 0.227. Upper limits: perfect reranker 0.298, highest score the labels allow 0.520." src="docs/figures/retrieval_recall_light.svg">
</picture>

### Half the wait was not the AI

Model calls dominate the analysis graph, but in these runs the graph was only about
half of the total. The rest was mostly reading the PDF, twice.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/latency_stages_dark.svg">
  <img alt="Median seconds per stage over 7 runs. Upload and first PDF parse 53.3, ingest with the second PDF parse 48.7, 18-node analysis graph 112.5, load the report 0.1." src="docs/figures/latency_stages_light.svg">
</picture>

## Bugs worth reading about

- **The reranker that never reranked.** It used a reasoning model with a 100-token
  limit, and the model spent all 100 on reasoning. The empty answer was caught and
  ignored. What gave it away was arithmetic: results with and without reranking agreed
  to 17 significant figures ([investigation](scripts/eval/retrieval/RERANK.md)).
- **A threshold nobody had calibrated.** A code comment described the study that should
  set it. The study was never run, so every recall score before it was too low
  ([calibration](scripts/eval/ceiling/CALIBRATION.md)).
- **The PDF that was parsed twice.** Upload parsed the whole file for one length check,
  then threw the result away. The fix cut the upload step from 4.33 s to 0.05 s (n=4
  per arm), but the change in total time was lost in the noise. It is off by default
  ([measurement](scripts/eval/E2E_DOUBLEPARSE.md)).
- **Resume that could not work.** The function existed, but the graph was built without
  anything to save its state. The working version survives a hard kill, and is off by
  default ([five causes](scripts/eval/CHECKPOINT_RESUME.md#1-what-was-broken)).

## Architecture

```mermaid
flowchart TD
    U[Draft PDF] --> Q[FastAPI, then a Celery worker]
    Q --> P[PDF parsing<br/>GROBID or Docling]
    P --> A
    subgraph G[LangGraph pipeline, 18 steps]
      A[Read the paper<br/>structure, profile, references, claims] --> B[Check the literature<br/>citations, search, gaps, citation judge]
      B --> C[Quality and structure checks, editor pass]
      C --> R1[Reviewer: methodology]
      C --> R2[Reviewer: literature]
      C --> R3[Reviewer: clarity]
      R1 --> J[Reviewer judge, meta-reviewer, report]
      R2 --> J
      R3 --> J
    end
    DB[(Postgres, pgvector)] --> B
    J --> UI[Report in the React app]
```

If the editor pass finds the draft unreviewable, the graph skips the reviewers and
goes straight to the report. The publish check scores every report, but by default it
does not block one.

| Path | Contents |
|---|---|
| [`services/backend/app/workflows/draft_analysis`](services/backend/app/workflows/draft_analysis) | The 18-step graph and its nodes |
| [`services/backend/app/services`](services/backend/app/services) | Parsing, retrieval, citation checks, publishing |
| [`services/backend/app/core`](services/backend/app/core) | Spend limits, tracing, configuration |
| [`services/frontend`](services/frontend) | React 19, TypeScript, Vite and Tailwind app |
| [`scripts/eval`](scripts/eval) | Evaluation harness, labels and raw results |
| [`infra`](infra) | Docker Compose profiles and Kubernetes manifests |

## Try it

> [!WARNING]
> **The pipeline and the evaluation harness make real, paid OpenAI calls.** Set
> `export NOESIS_LLM_KILL_SWITCH=1` first. It makes every model call fail instead of
> spending money. For a paid run, set `NOESIS_LLM_MAX_SPEND_USD` and
> `NOESIS_LLM_MAX_CALLS` instead.

These need Python 3 and nothing else. No API key, no packages:

```bash
git clone https://github.com/ashwinvijayakumar24/noesis.git
cd noesis
export NOESIS_LLM_KILL_SWITCH=1

make eval-gate                        # check the published results, as CI does
python3 scripts/eval/make_figures.py  # redraw the charts above from raw data
```

To run the tests, use Python 3.11:

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r services/backend/requirements.txt -r scripts/eval/requirements.txt

python -m pytest scripts/eval -q
(cd services/backend && python -m pytest tests/ -q --ignore=tests/e2e)
```

To see the frontend, including a scripted walkthrough at `/demo`, use Node 22 or later:

```bash
cd services/frontend && npm install
VITE_FREEZE_MODE=true VITE_SUPABASE_URL=http://localhost:54321 \
  VITE_SUPABASE_ANON_KEY=placeholder npx vite
```

The full app cannot be rebuilt from this repo alone: the earliest database migrations
are not included, and it needs your own Supabase project and OpenAI key. The parsers
and databases still run locally with Docker
([Compose profiles](infra/README-profiles.md)).

## Testing

In a fresh clone with no services running:

| Suite | Passed | Skipped | Expected failures |
|---|---|---|---|
| Backend | 1,133 | 40 | 5 |
| Evaluation harness | 1,015 | 61 | 0 |
| Frontend | 10 | 0 | 0 |

Skipped tests need a local database or large files that are not in the repo. The five
expected failures are known gaps, each marked with its reason: an input cap that was
never built, a placeholder review returned when a reviewer fails, and a scoring bug on
very short documents that fails three tests. CI runs all three suites without an API
key. Frontend lint still reports errors and does not block.

## What is not measured

- **Whether any change improved the critiques.** Model output varies between runs, and
  the samples are too small to tell.
- **Whether the four model-based judges inside the pipeline agree with a person.** They
  shape what a user sees, and none has been calibrated.
- **Labels from a second person.** The labels behind the threshold and the taxonomy
  come from one labeller.
- **Retrieval in production.** Those numbers come from a local database and a simpler
  PDF parser.
- **Whether 0.75 is the right publish threshold.**
- **How many people used it.** This repo has no usage data, and I make no claim.
- **Full costs.** The matching step was not metered for most of the project, so
  older cost figures are lower bounds.

## Documentation

| Document | What it covers |
|---|---|
| [Write-up](docs/WRITEUP.md) | The whole story: product, pipeline, findings, what I would change |
| [Documentation index](docs/README.md) | Every document, and which to read first |
| [Benchmark board](docs/BENCHMARKS.md) | Every recorded number with its sample size |
| [Measurements](docs/MEASUREMENTS.md) | How those numbers were produced |
| [Engineering log](docs/ENGINEERING_LOG.md) | The running record, with corrections left visible |
| [Evaluation guide](docs/EVAL_GUIDE.md) | Running the harness, and what CI checks |
| [Kubernetes](docs/K8S.md) | A local-cluster exercise: probes, autoscaling, rolling restarts |
| [Data sources](docs/DATA_SOURCES.md) | Where the papers, reviews and labels come from |

## Contributing

The project is paused, not abandoned. Issues and pull requests are welcome,
especially on known problems: the four uncalibrated judges, the BM25 scoring bug on
short documents, and trying a different embedding model. [AGENTS.md](AGENTS.md) has
the ground rules for people and coding agents.

## License

[MIT](LICENSE). It covers the code and the documents written for this project. The
bundled research data, the typeface and the university logos keep their own terms; see
[data sources](docs/DATA_SOURCES.md).
