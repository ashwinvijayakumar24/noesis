# Data sources and licenses

The evaluation data comes from other people's work. It keeps its own license.
The [MIT license](../LICENSE) covers only the code and documents written for this project. No customer data or customer manuscript is in
this repo.

| Data | Where | Source | License |
|---|---|---|---|
| Peer reviews, meta-reviews and decisions for 15 ICLR 2024 submissions | `scripts/eval/openreview/` | [OpenReview](https://openreview.net/group?id=ICLR.cc/2024/Conference) | Comments on OpenReview are released under [CC BY 4.0](https://openreview.net/legal/terms) |
| Titles and abstracts of the same 15 submissions | `scripts/eval/openreview/` | OpenReview | Each paper's own license, shown on its OpenReview page |
| Reference lists of those papers, matched to OpenAlex records | `scripts/eval/corpora/` | The papers, and [OpenAlex](https://openalex.org) | OpenAlex data is [CC0](https://docs.openalex.org/additional-help/faq) |
| Short quotes from the reviews, inside label files | `scripts/eval/ceiling/`, `scripts/eval/cases/` | OpenReview reviews above | CC BY 4.0 |
| Reference critiques of 10 published articles | `scripts/eval/gold/` | Written for this project | Same as the code |
| Labels: 212 review comments, 266 matcher pairs, 77 degraded-output judgements | `scripts/eval/ceiling/`, `scripts/eval/gate_calibration/` | Made for this project. Of the 77, a language model labelled 76 and a person labelled 1 | Same as the code |

**Papers are not included.** PDFs are gitignored. `fetch_openreview.py` and
`build_corpus.py` download them from the original hosts.

**Not covered by the code license:** the typeface in
`services/frontend/public/fonts/` and the university logos in
`services/frontend/public/`. They belong to their owners.

The 15 submissions are identified by OpenReview ID, which is also the file name. To
see a paper and its reviews, open `https://openreview.net/forum?id=<file name>`.
