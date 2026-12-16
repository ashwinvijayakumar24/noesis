# Noesis: what was built, and what measuring it showed

Noesis was a startup product that critiqued academic manuscripts before
submission. It is now paused. This is the story of the product, the pipeline
behind it, and the evaluation work that changed my mind about how well I
understood it.

The short version: building the pipeline was the easier half. When I measured it
properly, several parts turned out not to do what I believed. One step had never
run at all, and the evaluation itself was discarding most correct answers.

## Read this first: what the numbers are

- **Small samples.** Most figures come from 3 to 20 runs, or from labels on 3 to 15
  papers. Each one below states its sample size, written as *n*.
- **One laptop.** Timings were taken on a development machine with a local database,
  not in production.
- **One labeller.** The hand labels come from a single labeller. No second person
  has checked them.
- **No quality claim.** I cannot show that any change made the critiques better. The
  model's output varies too much between runs for the samples I could afford.

## The product

A researcher uploaded a draft PDF and, optionally, the papers it builds on. A few
minutes later they got a report: weaknesses a reviewer might raise, claims without
support, citations that do not say what the draft implies, and related work it
missed. Each finding pointed back to the text.

It never rewrote the draft. That was a deliberate line: the tool critiques, and the
author writes.

The [README](../README.md#status-paused-and-open-sourced) explains why it stopped.

## The pipeline

The analysis is a graph of 18 steps built with LangGraph, a library for wiring
model calls and ordinary code into a workflow. It runs in a background worker, so
the web request returns at once.

1. **Read the paper.** GROBID or Docling, two PDF parsers, recover the sections. The
   graph then extracts references and claims.
2. **Check it against the literature.** The graph searches the project's papers by
   meaning, maps citations to claims, finds gaps, and looks for outside sources. A
   model then judges whether the citations hold up.
3. **Review it.** Three reviewer personas read the draft in parallel: methodology,
   literature positioning, and clarity. A judge filters their comments and a
   meta-reviewer merges them.
4. **Publish.** The report is assembled and scored. The score is recorded, but by
   default a low score does not block the report.

Running the three reviewers in parallel makes the graph about 1.48× faster, a 32.5%
cut. That was measured with simulated model delays, n=20 runs per arm. Arithmetic on
3 real runs gave 1.52×. The two are not independent, because the simulated delays
were calibrated on those same 3 runs
([details](MEASUREMENTS.md#graph-latency-under-load)).

An older claim said parallel reviewers cut the time by 66%. That is impossible:
reviewers are 52% of the serial time, so even instant reviewers could not save more.

## What the evaluation work found

### The reranker had never reranked anything

After vector search, a small model was meant to reorder the results. It was a
reasoning model with a 100-token output limit. It spent all 100 tokens thinking and
returned an empty answer. The code caught the error and quietly kept the original
order.

I found it by arithmetic. The run "with reranking" matched the run without it to 17
significant figures, over 338 queries. A working reranker cannot do that.

Fixed, it moved recall@10 by 0.0003 (n=100 queries), so the bug had cost almost
nothing. *Recall@10* is the share of relevant papers that appear in the top ten
results. The lesson was about silence: the fallback was reasonable, but nothing
counted how often it fired. Now it does ([reranking](../scripts/eval/retrieval/RERANK.md)).

### The evaluation was throwing away correct answers

To score the pipeline, I compare its findings with what human reviewers wrote. A
cheap similarity filter picks candidate pairs and a model confirms them. The filter
used a threshold of 0.55. A code comment described the study that should have set
it, and nobody had run that study.

I ran it. On 266 hand-labelled pairs, 0.55 kept about 20% of true matches (95%
interval 8% to 42%). At 0.44 it keeps about 84% (63% to 94%). The pipeline's matched
comments on three papers went from 31 to 61 of 212, give or take 7, without a single
change to the pipeline ([calibration](../scripts/eval/ceiling/CALIBRATION.md)).

### Most human review comments are out of reach

All 212 comments from three papers were read and sorted by hand. Only 76 describe a defect
that an automated reviewer could find in the text. The rest are requests, need
expert knowledge or outside literature, depend on context, or are small copy edits.
Scoring against all 212 makes any system look worse than it is
([ceiling](../scripts/eval/ceiling/CEILING.md)).

### A perfect score that could not be anything else

The scoreboard showed precision of 1.0. *Precision* is the share of the tool's
findings that are correct. The formula also counted a finding as correct when a
model called it grounded, so it could hardly fail. Against what human reviewers
wrote, it was 0.27, and 11% of findings pointed at text that was not in the paper
(n=3 papers) ([log](ENGINEERING_LOG.md#-eval-precision-was-structurally-incapable-of-failing)).

### Retrieval was not limited by what I thought

I expected reranking or a larger candidate pool to help. Both were measured on the
same 338 queries:

| Change | Effect on recall@10, from 0.220 | Cost |
|---|---|---|
| A stronger reranker (cross-encoder) | +0.007 | 13.3 s more per query |
| Searching every chunk, with no limit | +0.003 | |
| Splitting text into smaller chunks | +0.001 | |
| Vectors twice as wide | +0.002 | |
| Combining keyword and vector search | −0.015 | |

A *perfect* reranker over the same candidates would reach 0.298. The labels cap the
score at 0.520, because many queries have more than ten relevant papers. What is left
to try is a different embedding model, the model that turns text into vectors
([first-stage recall](../scripts/eval/retrieval/FIRSTSTAGE.md),
[embedding width](../scripts/eval/retrieval/EMBEDDING.md)).

### The PDF was parsed twice

Upload parsed the whole PDF to check its length, then threw the result away. The
worker parsed it again. Across 7 runs of one paper, the median time from upload to
report was 213 seconds, and parsing took 39% of the average.

The fix cut the upload step from 4.33 to 0.05 seconds (median, n=4 per arm). I could not show a
faster total: by then the parser was healthy, parsing had dropped to 7% of the time,
and the saving was smaller than the noise. The fix is in the code but off by default
([double parse](../scripts/eval/E2E_DOUBLEPARSE.md)).

### Resume could not work

The code had a resume function, but the graph was built without the pieces that save
its state, so a run that died had to start over. I added a Postgres-backed saver and
tested it by killing the process at 9 points, 3 times each. All 27 runs resumed in a
fresh process. Those tests use the real graph with stand-in steps, so they cost
nothing.

How much it saves depends on when the crash happens. After the reviewer panel it
saves 88% of the run's cost, and averaged over every step it saves 31% (costs from
n=160 recorded step runs). It is off by default
([checkpoint and resume](../scripts/eval/CHECKPOINT_RESUME.md)).

## The agent comparison

I also built [`reviewer-agent`](https://github.com/ashwinvijayakumar24/reviewer-agent),
which does the same job with one autonomous agent choosing its own steps. Scored on
the same labels, the orchestrated version reached recall I could not tell apart from
the pipeline's (p ≈ 0.59; 12 agent runs against 6). It cost 2.5× less per verified
finding. The pipeline still matched slightly more comments, 21 against 19.

The pipeline ran without a literature corpus, and those scores predate the threshold
fix. Treat this as a comparison, not a verdict
([log](ENGINEERING_LOG.md#-the-agent-harness-scored-against-this-pipeline--githubcomashwinvijayakumar24reviewer-agent)).

## What I would do differently

1. **Build the evaluation first.** A control run, the same test with the new part
   off, would have exposed the dead reranker the first time it ran.
2. **Count every fallback.** The reranker, the keyword search and the metrics all
   failed quietly and returned something plausible. A fallback needs a counter.
3. **Check that a metric can fail.** Before trusting a score, feed it bad input and
   see it drop.
4. **Label early, with a second person.** The labels changed more conclusions here
   than any code did.
5. **Choose fewer steps.** Eighteen steps meant eighteen places for a silent fault.
   The simpler agent came close at lower cost.
6. **Talk about trust sooner.** The harder problem was whether reviewers and venues
   would accept a tool like this at all.

## Known gaps

- Five backend tests are marked as expected failures, each with its reason. Three
  expose a scoring bug that stops the false-"missing" check from firing on very short
  documents.
- The four model-based judges inside the pipeline have never been compared with a
  person.
- The full text of papers found through BibTeX import is never embedded, and draft
  text is never indexed for search. Both fail quietly.
- The database schema is only partly in the repo. Migrations 022 to 039 are here, the
  earlier ones are not, so the full app cannot be rebuilt from this repo alone.

The [documentation index](README.md) lists everything else.
