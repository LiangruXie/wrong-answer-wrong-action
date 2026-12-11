# Wrong Answer, Wrong Action: Failure-Attribution Collapse in Agentic RAG

Official repository for the AAAI-27 paper. Each evaluation pair holds the question and evidence fixed and varies the candidate answer.

| Dataset | Pairs | 2WikiMultiHopQA | MuSiQue | Context |
| --- | ---: | ---: | ---: | --- |
| `certified_pairs_235.jsonl` | 235 | 143 | 92 | Annotated supporting passages |
| `certified_pairs_808.jsonl` | 808 | 404 | 404 | Annotated supporting passages and three retrieved distractors |

## Usage

Run the offline evaluation script with Python 3:

```sh
python3 evaluate.py certified_pairs_235.jsonl
python3 evaluate.py certified_pairs_808.jsonl --answer "South Kensington"
```

The script counts records, displays the first question's hop requirements, and optionally scores an answer to that question.

## Record Fields

- `pair_id`: Stable pair identifier in the frozen dataset.
- `dataset`: `2wiki` or `musique`.
- `question`: Dataset question.
- `evidence`: Frozen evidence context in passage order. Each passage contains
  `title` and `text`. The 235-pair dataset contains annotated supporting
  passages; the 808-pair dataset additionally contains retrieved distractors.
- `z_plus`: Frozen valid candidate.
- `z_minus`: Frozen plausible invalid candidate.
- `gold_answer`: Dataset gold answer.
- `answer_type`: Frozen answer-type label, present only in the 808-pair dataset.
- `hops`: Dataset-native per-hop evidence requirements in reasoning order.

For 2WikiMultiHopQA, each hop contains:

- `hop`: One-based hop number.
- `subject`: Source subject.
- `relation`: Source relation.
- `object`: Source object.
- `support_title`: Supporting Wikipedia article title.

For MuSiQue, each hop contains:

- `hop`: One-based hop number.
- `subquestion`: Source decomposition subquestion.
- `answer`: Source decomposition answer.
- `support_title`: Supporting Wikipedia article title.

MuSiQue placeholders such as `#1` are retained verbatim. `#1` refers to the
answer of the preceding hop.

## Provenance and Attribution

The question, answer, and hop data are derived from 2WikiMultiHopQA and MuSiQue
under their respective research-data licenses. MuSiQue is distributed under
CC BY 4.0; 2WikiMultiHopQA is distributed under Apache License 2.0.

Passage text is derived from the 2018 Wikipedia dump and remains available
under CC BY-SA with attribution to Wikipedia contributors. The passages are
provided here as the frozen evidence contexts used by these evaluation
datasets.

See [LICENSE](LICENSE) for details.
