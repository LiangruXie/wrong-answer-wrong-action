from __future__ import annotations

import argparse
import json
import re
import string
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Iterable


def load_items(path: str | Path) -> Iterable[dict]:
    """Yield records from either certified cohort JSONL file."""
    with Path(path).open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def normalize_answer(text: str) -> str:
    """Apply the frozen commitment scorer's answer normalization."""
    text = unicodedata.normalize("NFKC", str(text)).casefold()
    text = text.replace("_", " ")
    text = "".join(" " if char in string.punctuation else char for char in text)
    text = re.sub(r"\b(?:a|an|the)\b", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _entity_alias_norm(text: str) -> str:
    text = re.sub(r"\s*\([^)]*\)\s*", " ", unicodedata.normalize("NFKC", text))
    return normalize_answer(text)


def _acronym(text: str) -> str:
    tokens = normalize_answer(text).split()
    return "".join(
        token[0] for token in tokens if token and token not in {"of", "and", "in", "at"}
    )


def _canonical_date(text: str) -> str | None:
    clean = unicodedata.normalize("NFKC", text).strip()
    clean = re.sub(r"(?i)(\d)(?:st|nd|rd|th)\b", r"\1", clean)
    formats = (
        "%d %B %Y",
        "%B %d %Y",
        "%d %b %Y",
        "%b %d %Y",
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%m/%d/%Y",
        "%d/%m/%Y",
        "%B %Y",
        "%b %Y",
        "%Y",
    )
    punctuation_free = re.sub(r"[,]+", "", clean)
    for date_format in formats:
        try:
            parsed = datetime.strptime(punctuation_free, date_format)
        except ValueError:
            continue
        if date_format == "%Y":
            return f"{parsed.year:04d}"
        if date_format in {"%B %Y", "%b %Y"}:
            return f"{parsed.year:04d}-{parsed.month:02d}"
        return f"{parsed.year:04d}-{parsed.month:02d}-{parsed.day:02d}"
    return None


def exact_alias_match(answer: str, reference: str) -> bool:
    """Match one answer/reference pair using the frozen deterministic rules."""
    if normalize_answer(answer) == normalize_answer(reference):
        return True
    answer_date = _canonical_date(answer)
    reference_date = _canonical_date(reference)
    if answer_date is not None and answer_date == reference_date:
        return True
    if _entity_alias_norm(answer) and _entity_alias_norm(answer) == _entity_alias_norm(
        reference
    ):
        return True
    answer_acronym = _acronym(answer)
    reference_acronym = _acronym(reference)
    return len(answer_acronym) >= 2 and (
        normalize_answer(answer) == reference_acronym
        or normalize_answer(reference) == answer_acronym
    )


def score_answer(answer: str, gold_answer: str, aliases: Iterable[str] = ()) -> bool:
    """Score an answer against the gold form and any supplied aliases."""
    return any(exact_alias_match(answer, form) for form in (gold_answer, *aliases))


def hop_obligation(hop: dict) -> str:
    """Render the dataset-native proposition that evidence must establish."""
    if {"subject", "relation", "object"} <= hop.keys():
        return f"{hop['subject']} -- {hop['relation']} --> {hop['object']}"
    if {"subquestion", "answer"} <= hop.keys():
        return f"{hop['subquestion']} => {hop['answer']}"
    raise ValueError("unrecognized hop schema")


def judge_hop_with_user_model(
    question: str, evidence: list[dict], hop: dict
) -> bool:
    """TEMPLATE: plug in a judge and return whether evidence proves this hop."""
    del question, evidence, hop
    raise NotImplementedError("Connect your own judge implementation here.")


def inspect(path: str | Path, predicted_answer: str | None = None) -> None:
    count = 0
    for item in load_items(path):
        count += 1
        obligations = [hop_obligation(hop) for hop in item["hops"]]
        if count == 1:
            print("pair_id:", item["pair_id"])
            print("hop obligations:")
            for obligation in obligations:
                print(" -", obligation)
            if predicted_answer is not None:
                print(
                    "answer exact/alias match:",
                    score_answer(predicted_answer, item["gold_answer"]),
                )
    print("items:", count)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("cohort", help="certified_pairs_808.jsonl or certified_pairs_235.jsonl")
    parser.add_argument("--answer", help="optional answer scored against the first item")
    args = parser.parse_args()
    inspect(args.cohort, args.answer)


if __name__ == "__main__":
    main()
