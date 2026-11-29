#!/usr/bin/env python3
"""Build dist/ from the source lists in sources/ and this project's own data in data/.

    python3 build.py            write dist/
    python3 build.py --check    fail (exit 1) if dist/ isn't what the sources make

No dependencies beyond the standard library. The rules:

* Each source's words become rows keyed by (language, term), the term case-folded with its
  spaces collapsed. dsojevic's ``a|b|c`` variants are separate rows sharing a canonical form.
* Levels are mild, strong or severe. Surge AI's are ratings. dsojevic's 1-4 map to
  mild, mild, strong, severe; its 3 is the list's starting value for unrated entries, so it
  counts as a default, not a rating. LDNOOBW has none.
* The merged level: an override in data/overrides.csv wins; else the strongest rated level;
  else the strongest default; else no level (``rating`` none, for the consumer to decide).
* Categories are the union of every source's, as the slugs in CATEGORIES.
* A word in data/exceptions/<lang>.txt is left out and listed in dist/exceptions.csv.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LEVELS = ("mild", "strong", "severe")
RANK = {level: i for i, level in enumerate(LEVELS, 1)}

CATEGORIES = {
    # Surge AI
    "sexual anatomy / sexual acts": "sexual",
    "sexual orientation / gender": "orientation",
    "racial / ethnic slurs": "slur",
    "other / general insult": "insult",
    "bodily fluids / excrement": "bodily",
    "mental disability": "disability",
    "physical disability": "disability",
    "animal references": "animal",
    "religious offense": "religious",
    "physical attributes": "appearance",
    "political": "political",
    # dsojevic tags
    "sexual": "sexual",
    "lgbtq": "orientation",
    "racial": "slur",
    "religious": "religious",
    "shock": "shock",
    "general": "general",
}
DSOJEVIC_LEVELS = {1: "mild", 2: "mild", 3: "strong", 4: "severe"}
DSOJEVIC_DEFAULT = 3
# LDNOOBW file name -> language tag.
LDNOOBW_LANGS = {"fr-CA-u-sd-caqc": "fr-CA"}

COLUMNS = ["lang", "term", "canonical", "level", "rating", "categories", "sources"]


def norm(term: str) -> str:
    return re.sub(r"\s+", " ", term.strip()).casefold()


@dataclass
class Claim:
    source: str
    level: str | None = None
    rated: bool = False
    categories: set[str] = field(default_factory=set)
    canonical: str | None = None

    def label(self) -> str:
        if not self.level:
            return self.source
        return f"{self.source}:{self.level}{'' if self.rated else '*'}"


@dataclass
class Entry:
    lang: str
    term: str
    claims: list[Claim] = field(default_factory=list)
    override: dict | None = None

    def merged(self) -> dict:
        rated = [c.level for c in self.claims if c.level and c.rated]
        default = [c.level for c in self.claims if c.level and not c.rated]
        categories = set().union(*(c.categories for c in self.claims)) if self.claims else set()
        if self.override:
            level, rating = self.override["level"], "rated"
            if self.override["categories"]:
                categories = set(self.override["categories"])
        elif rated:
            level, rating = max(rated, key=RANK.get), "rated"
        elif default:
            level, rating = max(default, key=RANK.get), "default"
        else:
            level, rating = "", "none"
        canonical = next((c.canonical for c in self.claims if c.canonical), None) or self.term
        sources = [c.label() for c in self.claims] + (["override"] if self.override else [])
        return {
            "lang": self.lang, "term": self.term, "canonical": norm(canonical), "level": level, "rating": rating,
            "categories": ";".join(sorted(categories)), "sources": ";".join(sources),
        }


class Lists:
    def __init__(self) -> None:
        self.entries: dict[tuple[str, str], Entry] = {}
        self.substring_exceptions: list[dict] = []

    def claim(self, lang: str, term: str, claim: Claim) -> None:
        key = (lang, norm(term))
        if not key[1]:
            return
        entry = self.entries.setdefault(key, Entry(lang, key[1]))
        entry.claims.append(claim)


def read_surge(path: Path, lists: Lists) -> None:
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            level = (row.get("severity_description") or "").strip().lower()
            cats = {CATEGORIES[c.strip()] for c in (row.get(f"category_{i}") for i in (1, 2, 3)) if c and c.strip() in CATEGORIES}
            unknown = [c for c in (row.get(f"category_{i}") for i in (1, 2, 3)) if c and c.strip() and c.strip() not in CATEGORIES]
            if unknown:
                raise ValueError(f"Surge AI category not mapped: {unknown}")
            if level not in RANK:
                raise ValueError(f"Surge AI level not known for {row['text']!r}: {level!r}")
            lists.claim("en", row["text"], Claim("surge-ai", level, True, cats, row.get("canonical_form_1") or None))


def read_dsojevic(path: Path, lists: Lists) -> None:
    for item in json.loads(path.read_text(encoding="utf-8")):
        severity = int(item["severity"])
        tags = item.get("tags", [])
        unknown = [t for t in tags if t not in CATEGORIES]
        if unknown:
            raise ValueError(f"dsojevic tag not mapped: {unknown}")
        cats = {CATEGORIES[t] for t in tags}
        for variant in item["match"].split("|"):
            lists.claim("en", variant, Claim("dsojevic", DSOJEVIC_LEVELS[severity], severity != DSOJEVIC_DEFAULT, set(cats), item["id"]))
        for pattern in item.get("exceptions", []):
            lists.substring_exceptions.append({"lang": "en", "term": norm(item["id"]), "pattern": pattern, "source": "dsojevic"})


def read_ldnoobw(folder: Path, files: list[str], lists: Lists) -> None:
    for name in files:
        lang = LDNOOBW_LANGS.get(name, name)
        for line in (folder / name).read_text(encoding="utf-8").splitlines():
            if line.strip():
                lists.claim(lang, line, Claim("ldnoobw"))


def read_words(path: Path) -> dict[str, str]:
    """word -> reason, from a one-per-line file with "#" comments."""
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        word, _, reason = line.partition("#")
        if word.strip():
            out[norm(word)] = reason.strip()
    return out


def read_overrides(path: Path) -> dict[tuple[str, str], dict]:
    out = {}
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            level = row["level"].strip().lower()
            if level not in RANK:
                raise ValueError(f"overrides.csv: level must be one of {LEVELS}: {row}")
            cats = [c.strip() for c in (row.get("categories") or "").split(";") if c.strip()]
            bad = [c for c in cats if c not in set(CATEGORIES.values())]
            if bad:
                raise ValueError(f"overrides.csv: unknown categories {bad}")
            out[(row["lang"].strip(), norm(row["term"]))] = {"level": level, "categories": cats, "note": row.get("note", "")}
    return out


def build(root: Path = ROOT) -> dict[str, str]:
    """The dist/ files' contents, by name."""
    sources = json.loads((root / "sources/SOURCES.json").read_text(encoding="utf-8"))
    lists = Lists()
    read_surge(root / "sources/surge-ai/profanity_en.csv", lists)
    read_dsojevic(root / "sources/dsojevic/en.json", lists)
    read_ldnoobw(root / "sources/ldnoobw", sources["ldnoobw"]["files"], lists)

    for key, override in read_overrides(root / "data/overrides.csv").items():
        lists.entries.setdefault(key, Entry(*key)).override = override

    excepted = []
    for path in sorted((root / "data/exceptions").glob("*.txt")):
        lang = path.stem
        for word, reason in read_words(path).items():
            entry = lists.entries.pop((lang, word), None)
            excepted.append({"lang": lang, "term": word, "reason": reason,
                             "sources": ";".join(c.source for c in entry.claims) if entry else ""})

    rows = sorted((e.merged() for e in lists.entries.values()), key=lambda r: (r["lang"], r["term"]))
    files = {
        "profanity_levels.csv": _csv(COLUMNS, rows),
        "exceptions.csv": _csv(["lang", "term", "reason", "sources"], sorted(excepted, key=lambda r: (r["lang"], r["term"]))),
        "substring_exceptions.csv": _csv(["lang", "term", "pattern", "source"],
                                         sorted(lists.substring_exceptions, key=lambda r: (r["term"], r["pattern"]))),
    }
    files["stats.json"] = json.dumps(_stats(root, sources, rows, files), indent=2, ensure_ascii=False) + "\n"
    return files


def _csv(columns: list[str], rows: list[dict]) -> str:
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def _stats(root: Path, sources: dict, rows: list[dict], files: dict[str, str]) -> dict:
    by_lang: dict[str, dict] = {}
    for r in rows:
        s = by_lang.setdefault(r["lang"], {"terms": 0, "mild": 0, "strong": 0, "severe": 0, "unrated": 0})
        s["terms"] += 1
        s[r["level"] or "unrated"] += 1
    return {
        "version": (root / "VERSION").read_text(encoding="utf-8").strip(),
        "terms": len(rows),
        "rating": {k: sum(1 for r in rows if r["rating"] == k) for k in ("rated", "default", "none")},
        "languages": dict(sorted(by_lang.items())),
        "sources": {k: {"commit": v["commit"], "licence": v["licence"]} for k, v in sources.items()},
        "sha256": {name: hashlib.sha256(text.encode()).hexdigest() for name, text in sorted(files.items())},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true", help="fail if dist/ is out of date")
    args = parser.parse_args(argv)
    files = build()
    dist = ROOT / "dist"
    if args.check:
        stale = [n for n, text in files.items() if not (dist / n).exists() or (dist / n).read_text(encoding="utf-8") != text]
        if stale:
            print(f"dist/ is out of date ({', '.join(stale)}): run python3 build.py", file=sys.stderr)
            return 1
        print("dist/ is up to date")
        return 0
    dist.mkdir(exist_ok=True)
    for name, text in files.items():
        (dist / name).write_text(text, encoding="utf-8")
    stats = json.loads(files["stats.json"])
    print(f"{stats['terms']} terms in {len(stats['languages'])} languages ({stats['rating']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
