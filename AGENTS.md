# Guide for coding agents and contributors

Noesis critiques academic manuscripts. It was a startup; it is now paused, with no
running backend. The repo is a record of the engineering, and the evaluation
harness is its most active part. Start with [README.md](README.md), then
[docs/README.md](docs/README.md).

## Where things are

| Path | Contents |
|---|---|
| `services/backend/app/workflows/draft_analysis/` | The 18-node LangGraph pipeline (`graph.py`, `nodes/`) |
| `services/backend/app/services/` | Parsing, retrieval, citation checks, publishing |
| `services/backend/app/core/llm_budget.py` | Spend limits for every LLM call |
| `services/frontend/` | React app. `src/config/site.ts` holds the paused-site flag |
| `scripts/eval/` | Evaluation harness, measurements and their raw results |
| `infra/` | Docker Compose profiles and Kubernetes manifests |

## Before you run anything

The eval harness and the pipeline make paid OpenAI calls. Set the kill switch first:

```bash
export NOESIS_LLM_KILL_SWITCH=1   # every LLM call raises LLMCallBlocked
```

For a paid run, set `NOESIS_LLM_MAX_SPEND_USD` and `NOESIS_LLM_MAX_CALLS` instead.

## Checks

```bash
make eval-gate                                                       # stdlib only
python -m pytest scripts/eval -q
cd services/backend && python -m pytest tests/ -q --ignore=tests/e2e
cd services/frontend && npm run build
```

## Rules

- **Every number carries its sample size, caveat and source file.** `make eval-gate`
  checks for a missing sample size.
- **Results are append-only.** Never edit or delete a line in
  `scripts/eval/results/`. Mark a bad run invalid and say why.
- **Never compare retrieval numbers from different label snapshots.** The labels and
  the corpus both changed between them.
- **`docs/BENCHMARKS.md` and `docs/benchmarks.json` are generated.** Change
  `scripts/eval/benchmarks.py`, not the files. Regenerating needs raw result files
  that are too large to commit, so `make benchmarks` on a fresh clone would remove
  data. Charts come from `scripts/eval/make_figures.py`.
- **OpenAI calls use `max_completion_tokens`**, not `max_tokens`. Reasoning models
  spend that budget on reasoning first, so leave room for the answer.
- **Database access goes through `supabase.table()`.** The eval harness uses a local
  pgvector container instead.
- **The product critiques. It never rewrites the author's draft.**
- Keep changes small, match the surrounding style, and do not mix in unrelated edits.
- Never commit secrets. `.env` files are gitignored.
