"""Draw the README charts from committed data. Standard library only.

    python scripts/eval/make_figures.py

Every bar is read from a file in the repo; no number is typed in by hand. Writes
light and dark SVGs to docs/figures/. Costs nothing and calls no API.
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVAL = ROOT / "scripts" / "eval"
OUT = ROOT / "docs" / "figures"

# Blue and orange stay distinct under red-green and blue-yellow colour blindness.
THEMES = {
    "light": {"bg": "#ffffff", "ink": "#191919", "muted": "#666666", "axis": "#d9d9d9",
              "a": "#257de0", "b": "#f47230"},
    "dark": {"bg": "#191919", "ink": "#efefef", "muted": "#9c9c9c", "axis": "#444444",
             "a": "#338ced", "b": "#e76624"},
}
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
W, LEFT, RIGHT, BAR = 760, 250, 80, 18


def bar_chart(title, subtitle, rows, xmax, legend, theme) -> str:
    """rows: (label, value, text, series 'a'|'b', starts_group)."""
    t = THEMES[theme]
    top = 78 + (24 if legend else 0)
    parts, y = [], top + 6
    for label, value, text, series, group in rows:
        y += 14 if group else 0
        w = max(value / xmax * (W - LEFT - RIGHT), 1)
        r = min(4, w / 2)
        mid = y + BAR / 2 + 4.5
        parts.append(
            f'<text x="{LEFT - 12}" y="{mid}" text-anchor="end" fill="{t["ink"]}">{label}</text>'
            f'<path d="M{LEFT} {y}h{w - r:.1f}q{r} 0 {r} {r}v{BAR - 2 * r}q0 {r} -{r} {r}'
            f'H{LEFT}z" fill="{t[series]}"/>'
            f'<text x="{LEFT + w + 8:.1f}" y="{mid}" fill="{t["ink"]}" '
            f'font-weight="600">{text}</text>')
        y += BAR + 10
    key, x = "", 24
    for series, name in legend:
        key += (f'<rect x="{x}" y="76" width="12" height="12" rx="3" fill="{t[series]}"/>'
                f'<text x="{x + 18}" y="86.5" fill="{t["muted"]}">{name}</text>')
        x += 40 + 7 * len(name)
    h = y + 12
    alt = "; ".join(f"{label}: {text}" for label, _, text, _, _ in rows)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" '
            f'height="{h}" font-family="{FONT}" font-size="13" role="img">'
            f"<title>{title}. {alt}</title>"
            f'<rect width="{W}" height="{h}" rx="8" fill="{t["bg"]}"/>'
            f'<text x="24" y="34" font-size="17" font-weight="600" fill="{t["ink"]}">{title}</text>'
            f'<text x="24" y="56" fill="{t["muted"]}">{subtitle}</text>{key}'
            f'<line x1="{LEFT}" y1="{top}" x2="{LEFT}" y2="{y - 4}" stroke="{t["axis"]}"/>'
            + "".join(parts) + "</svg>\n")


def latency():
    """Median seconds per stage, pooled over both GROBID sessions.

    The first run of each session is the warmup that E2E_LATENCY.md discards.
    """
    runs = []
    for line in (EVAL / "results" / "e2e_latency.jsonl").read_text().splitlines():
        record = json.loads(line)
        if record["config"]["pdf_parser"] == "grobid":
            runs += [r for r in record["runs"][record["summary"]["n_warmup_discarded"]:] if r["ok"]]
    rows = []
    for label, stage in (("Upload and first PDF parse", "upload_request"),
                         ("Ingest, second PDF parse", "ingest"),
                         ("18-node analysis graph", "graph"),
                         ("Load the report", "first_read")):
        v = statistics.median(r["stage_seconds"][stage] for r in runs)
        rows.append((label, v, f"{v:.1f} s", "a", False))
    total = statistics.median(r["visible_total_seconds"] for r in runs)
    return (f"Where a {total:.0f}-second analysis spends its time",
            f"Median seconds per stage, {len(runs)} runs of one paper with real model calls",
            rows, 130, [])


def matcher():
    """Recall and precision of the matcher's similarity filter at two thresholds."""
    sweep = json.loads((EVAL / "ceiling" / "sweep_dense.json").read_text())["sweep"]
    at = {round(p["threshold"], 2): p for p in sweep}
    n = sum(json.loads((EVAL / "ceiling" / f).read_text())["n"]
            for f in ("pair_labels.json", "hand_labels_dense.json"))
    rows = []
    for metric, name in (("recall", "True matches kept"), ("precision", "Kept pairs that are true")):
        for threshold, series in ((0.55, "b"), (0.44, "a")):
            v = 100 * at[threshold][metric]
            rows.append((f"{name}, {threshold}", v, f"{v:.0f}%", series,
                         metric == "precision" and threshold == 0.55))
    return ("The evaluation was discarding four in five true matches",
            f"Similarity threshold before and after calibration on {n} hand-labelled pairs",
            rows, 100, [("b", "0.55, never calibrated"), ("a", "0.44, calibrated")])


def retrieval():
    """recall@10 by method on one label snapshot, with the limits beside it."""
    board = json.loads((ROOT / "docs" / "benchmarks.json").read_text())["retrieval"]["headline"]
    runs = {r["run_id"]: r for r in board}
    rows, shared = [], set()
    for label, run_id in (("Keyword, as first shipped", "354f3eb41c1c"),
                          ("Keyword, query fixed", "09be82d4c38d"),
                          ("Hybrid (vector + keyword)", "c82e9befb39b"),
                          ("Vector search", "8bae392cafd7"),
                          ("Vector + cross-encoder", "cc6db8bc0388")):
        run = runs[run_id]
        m = next(x for x in run["metrics"] if x["metric"] == "recall@10")
        shared.add((run["labels_fingerprint"], run["n_queries_scored"], m["ceiling"]))
        rows.append((label, m["value"], f"{m['value']:.3f}", "a", False))
    # One snapshot, one query count and one ceiling, or the bars are not comparable.
    (_, n, ceiling), = shared
    arms = json.loads((EVAL / "results" / "embedding_arms.jsonl").read_text().splitlines()[-1])
    oracle = arms["arms"][0]["pool_oracle@10"]
    rows += [("Perfect reranker, same pool", oracle, f"{oracle:.3f}", "b", True),
             ("Highest score the labels allow", ceiling, f"{ceiling:.3f}", "b", False)]
    return ("Reranking barely moves retrieval, and could not move it far",
            f"recall@10 over {n} queries: share of relevant papers found in the top ten",
            rows, 0.6, [("a", "Measured"), ("b", "Upper limits")])


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("latency_stages", latency), ("matcher_threshold", matcher),
                     ("retrieval_recall", retrieval)):
        spec = fn()
        for theme in THEMES:
            (OUT / f"{name}_{theme}.svg").write_text(bar_chart(*spec, theme))
        print(name, spec[1], [(r[0], r[2]) for r in spec[2]])


if __name__ == "__main__":
    main()
