#!/usr/bin/env python3
"""Find words the list doesn't have yet, from vetted sources (docs/SOURCES-TO-WATCH.md).

    python3 check.py --cache ~/.cache/profanity-levels --out candidates.json

It proposes and never changes the list: docs/CHECKING.md says what happens to its output.
Standard library only. Today it reads Kaikki.org's extract of English Wiktionary, which covers
every language Wiktionary has; other sources plug in the same way (a function yielding
``Sense``).

The rules, in order:

* **Tagged:** a sense tagged vulgar, offensive, derogatory, pejorative, slur or taboo, or a
  coded one (euphemistic + Internet / slang, or labelled algospeak).
* **Current:** not obsolete, archaic or dated, and not a request for verification /
  deletion or a protologism.
* **Attested:** the sense has at least ``--min-quotations`` quotations with a reference (Wiktionary's
  attestation rule, which keeps out made-up and joke words).
* **New:** not already in dist/profanity_levels.csv for that language, not an exception and not
  in data/rejected/<lang>.txt.
* **Unambiguous:** when most of the word's senses are ordinary ones (*cat*), it is listed under
  ``ambiguous`` for a person, never proposed.
* **Bad language, not just unkind:** a word labelled only derogatory / pejorative (*bumf*,
  *quisling*) is listed under ``derogatory_only``, never proposed, unless it is a slur.

Candidates are ranked by their most recent quotation, so new slang comes first, and capped at
``--limit``.
"""

from __future__ import annotations

import argparse
import csv
import email.utils
import gzip
import hashlib
import json
import re
import sys
import time
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Iterator

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))  # build.py beside it, also under python3 -I
import build  # noqa: E402

KAIKKI_URL = "https://kaikki.org/dictionary/raw-wiktextract-data.jsonl.gz"
USER_AGENT = "profanity-levels-check/1 (https://github.com/storizzi/profanity-levels)"

OFFENSIVE = {"vulgar", "offensive", "derogatory", "pejorative", "slur", "taboo"}
# Disparaging but not, by itself, bad language (bumf, quisling): listed apart, never proposed.
DEROGATORY_ONLY = {"derogatory", "pejorative"}
CODED = {"euphemistic"}
CODED_WITH = {"Internet", "slang"}
NOT_CURRENT = {"obsolete", "archaic", "dated", "historical"}
NOT_ATTESTED_CATEGORIES = re.compile(r"requests for (verification|deletion)|protologism", re.I)
YEAR = re.compile(r"\b(1[5-9]\d\d|20\d\d)\b")


@dataclass
class Sense:
    lang: str
    word: str
    pos: str
    tags: set[str]
    glosses: list[str]
    quotations: list[dict]
    categories: list[str]
    source: str
    offensive: bool = False
    coded: bool = False


@dataclass
class Candidate:
    lang: str
    term: str
    senses: list[Sense] = field(default_factory=list)
    ordinary_senses: int = 0

    def latest_year(self) -> int:
        years = [int(y) for s in self.senses for q in s.quotations for y in YEAR.findall(q.get("ref", ""))[:1]]
        return max(years, default=0)

    def as_dict(self) -> dict:
        tags = sorted(set().union(*(s.tags & (OFFENSIVE | CODED | CODED_WITH) for s in self.senses)))
        best = max(self.senses, key=lambda s: len(s.quotations))
        quote = sorted(best.quotations, key=lambda q: -max((int(y) for y in YEAR.findall(q.get("ref", ""))), default=0))[0]
        level, reason = suggest_level(self)
        return {
            "lang": self.lang, "term": self.term, "pos": sorted({s.pos for s in self.senses}),
            "labels": tags, "glosses": [g for s in self.senses for g in s.glosses][:4],
            "quotations": sum(len(s.quotations) for s in self.senses), "latest_year": self.latest_year(),
            "citation": {"text": quote.get("text", "")[:300], "ref": quote.get("ref", "")[:300]},
            "categories": category_hints(self), "suggested_level": level, "reason": reason,
            "ordinary_senses": self.ordinary_senses, "source": best.source,
        }


def suggest_level(c: Candidate) -> tuple[str, str]:
    """A suggestion for the person reviewing, from the labels (docs/CHECKING.md step 5)."""
    tags = set().union(*(s.tags for s in c.senses))
    cats = " ".join(x for s in c.senses for x in s.categories).lower()
    if "slur" in tags or "ethnic slurs" in cats:
        return "severe", "labelled a slur"
    if "offensive" in tags and "vulgar" in tags:
        return "severe", "labelled offensive and vulgar"
    if "offensive" in tags or "vulgar" in tags or "taboo" in tags:
        return "strong", "labelled " + ("offensive" if "offensive" in tags else "vulgar" if "vulgar" in tags else "taboo")
    if tags & {"derogatory", "pejorative"}:
        return "mild", "labelled derogatory"
    return "mild", "a coded or euphemistic term"


def category_hints(c: Candidate) -> list[str]:
    cats = " ".join(x for s in c.senses for x in s.categories).lower()
    glosses = " ".join(g for s in c.senses for g in s.glosses).lower()
    hints = []
    if "slur" in cats or "ethnic" in cats or any("slur" in s.tags for s in c.senses):
        hints.append("slur")
    if re.search(r"\b(penis|vagina|vulva|sex|sexual|intercourse|masturbat|genital|breast|anus|orgasm)", glosses):
        hints.append("sexual")
    if re.search(r"\b(homosexual|gay|lesbian|transgender|effeminate)", glosses):
        hints.append("orientation")
    if re.search(r"\b(faeces|feces|excrement|urine|urinate|defecat|fart|vomit)", glosses):
        hints.append("bodily")
    if re.search(r"\b(stupid|idiot|contemptible|despicable|unpleasant person|fool)", glosses):
        hints.append("insult")
    return hints


# -- sources --------------------------------------------------------------------

def fetch(url: str, cache: Path) -> tuple[Path, dict]:
    """Download ``url`` into ``cache`` unless the copy there is current (If-Modified-Since)."""
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / url.rsplit("/", 1)[-1]
    meta_path = target.with_name(target.name + ".meta.json")
    meta = json.loads(meta_path.read_text()) if meta_path.exists() and target.exists() else {}
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    if meta.get("last_modified"):
        req.add_header("If-Modified-Since", meta["last_modified"])
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            partial = target.with_name(target.name + ".part")
            digest = hashlib.sha256()
            with partial.open("wb") as fh:
                while chunk := resp.read(1 << 20):
                    fh.write(chunk)
                    digest.update(chunk)
            partial.replace(target)
            meta = {"url": url, "last_modified": resp.headers.get("Last-Modified"), "sha256": digest.hexdigest(),
                    "fetched_at": email.utils.formatdate(time.time(), usegmt=True)}
            meta_path.write_text(json.dumps(meta, indent=2))
    except urllib.error.HTTPError as exc:
        if exc.code != 304:
            raise
    return target, meta


def kaikki_senses(path: Path, langs: set[str]) -> Iterator[list[Sense]]:
    """Each Wiktionary entry (one word, one part of speech) in ``langs`` as its senses."""
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as fh:
        for line in fh:
            if '"lang_code"' not in line:
                continue
            entry = json.loads(line)
            lang = entry.get("lang_code")
            if lang not in langs or not entry.get("word"):
                continue
            senses = []
            for s in entry.get("senses", []):
                tags = set(s.get("tags") or []) | set(s.get("raw_tags") or [])
                quotes = [q for q in s.get("examples") or [] if q.get("type") == "quotation" and q.get("ref")]
                sense = Sense(lang, entry["word"], entry.get("pos", ""), tags, s.get("glosses") or [], quotes,
                              s.get("categories") or [], "kaikki:en-wiktionary")
                labels = " ".join([*tags, *(s.get("qualifier") or "").split()]).lower()
                sense.offensive = bool(tags & OFFENSIVE)
                sense.coded = bool(tags & CODED and tags & CODED_WITH) or "algospeak" in labels
                senses.append(sense)
            if senses:
                yield senses


# -- the check ------------------------------------------------------------------

def known_terms(root: Path) -> set[tuple[str, str]]:
    known = set()
    with (root / "dist/profanity_levels.csv").open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            known.add((row["lang"].split("-")[0], row["term"]))
    for folder in ("data/exceptions", "data/rejected"):
        for path in (root / folder).glob("*.txt"):
            known |= {(path.stem, w) for w in build.read_words(path)}
    return known


def list_languages(root: Path) -> set[str]:
    with (root / "dist/profanity_levels.csv").open(newline="", encoding="utf-8") as fh:
        return {row["lang"].split("-")[0] for row in csv.DictReader(fh)}


def check(entries: Iterable[list[Sense]], known: set[tuple[str, str]], *, min_quotations: int = 1,
          limit: int = 200) -> dict:
    found: dict[tuple[str, str], Candidate] = {}
    ordinary: dict[tuple[str, str], int] = {}
    counts = {"entries": 0, "tagged": 0, "not_current": 0, "unattested": 0, "known": 0}
    unattested: dict[tuple[str, str], dict] = {}
    for senses in entries:
        counts["entries"] += 1
        for s in senses:
            key = (s.lang, build.norm(s.word))
            if not (s.offensive or s.coded):
                if not s.tags & NOT_CURRENT:
                    ordinary[key] = ordinary.get(key, 0) + 1
                continue
            counts["tagged"] += 1
            if s.tags & NOT_CURRENT or any(NOT_ATTESTED_CATEGORIES.search(c) for c in s.categories):
                counts["not_current"] += 1
                continue
            if key in known:
                counts["known"] += 1
                continue
            if len(s.quotations) < min_quotations:
                counts["unattested"] += 1
                unattested.setdefault(key, {"lang": s.lang, "term": key[1], "labels": sorted(s.tags & (OFFENSIVE | CODED)),
                                            "glosses": s.glosses[:2]})
                continue
            found.setdefault(key, Candidate(*key)).senses.append(s)
    proposed, ambiguous, derogatory = [], [], []
    for key, cand in found.items():
        unattested.pop(key, None)
        cand.ordinary_senses = ordinary.get(key, 0)
        strong_labels = set().union(*(s.tags for s in cand.senses)) & (OFFENSIVE - DEROGATORY_ONLY)
        coded = any(s.coded for s in cand.senses)
        if cand.ordinary_senses > len(cand.senses):
            ambiguous.append(cand)
        elif not strong_labels and not coded and not category_hints(cand).count("slur"):
            derogatory.append(cand)
        else:
            proposed.append(cand)
    rank = lambda c: (-c.latest_year(), -sum(len(s.quotations) for s in c.senses), c.lang, c.term)  # noqa: E731
    proposed.sort(key=rank)
    ambiguous.sort(key=rank)
    derogatory.sort(key=rank)
    counts.update(proposed=len(proposed), ambiguous=len(ambiguous), derogatory_only=len(derogatory),
                  unattested_words=len(unattested))
    return {
        "counts": counts,
        "candidates": [c.as_dict() for c in proposed[:limit]],
        "more": max(0, len(proposed) - limit),
        "ambiguous": [c.as_dict() for c in ambiguous[:limit]],
        "derogatory_only": [c.as_dict() for c in derogatory[:limit]],
        "unattested": sorted(unattested.values(), key=lambda r: (r["lang"], r["term"]))[:limit],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cache", type=Path, required=True, help="where downloads are kept between runs")
    parser.add_argument("--out", type=Path, required=True, help="the candidates file to write (JSON)")
    parser.add_argument("--source", help="a local Kaikki JSONL(.gz) instead of downloading it")
    parser.add_argument("--limit", type=int, default=200, help="most candidates to propose in one run")
    parser.add_argument("--min-quotations", type=int, default=1, help="dated quotations a sense needs")
    args = parser.parse_args(argv)
    if args.source:
        path, meta = Path(args.source), {"url": args.source}
    else:
        path, meta = fetch(KAIKKI_URL, args.cache)
    result = check(kaikki_senses(path, list_languages(ROOT)), known_terms(ROOT),
                   min_quotations=args.min_quotations, limit=args.limit)
    result["snapshots"] = [{"source": "kaikki:en-wiktionary", **meta}]
    result["list_version"] = (ROOT / "VERSION").read_text().strip()
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    c = result["counts"]
    print(f"{c['proposed']} new words ({len(result['candidates'])} written), {c['ambiguous']} ambiguous, "
          f"{c['derogatory_only']} only derogatory, "
          f"{c['unattested_words']} without quotations, from {c['entries']} entries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
