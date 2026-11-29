"""check.py on a small made-up Kaikki file (never the real dump or the network)."""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check  # noqa: E402

Q = lambda year: {"type": "quotation", "ref": f"{year}, A. Writer, A Book:", "text": "…"}  # noqa: E731


def entry(word, *senses, lang="en", pos="noun"):
    return {"word": word, "lang_code": lang, "pos": pos, "senses": [
        {"tags": tags, "glosses": [gloss], "examples": quotes, "categories": cats} for tags, gloss, quotes, cats in senses]}


ENTRIES = [
    entry("zonk", (["vulgar"], "Already in the list.", [Q(2020)], [])),
    entry("splonk", (["vulgar"], "A penis.", [Q(2012), Q(2019)], [])),
    entry("grunf", (["offensive", "slur"], "A slur.", [Q(2023)], ["English ethnic slurs"])),
    entry("wumble", (["derogatory"], "A stupid person.", [Q(1998)], [])),
    entry("unbirth", (["euphemistic", "Internet"], "To die (to get past filters).", [Q(2021)], [])),
    entry("fibblesnark", (["vulgar"], "Made up, no quotation.", [], [])),
    entry("hogswaddle", (["vulgar", "obsolete"], "Old.", [Q(1600)], [])),
    entry("plonkaroo", (["vulgar"], "Under verification.", [Q(2022)], ["Requests for verification in English entries"])),
    entry("kitter", ([], "A small cat.", [], []), ([], "A toy.", [], []), (["vulgar"], "A vulva.", [Q(2005)], [])),
    entry("merdeux", (["vulgar"], "French insult.", [Q(2015)], []), lang="fr"),
    entry("snorg", (["vulgar"], "Not a language the list has.", [Q(2015)], []), lang="xx"),
    entry("peterkin", (["vulgar"], "An exception.", [Q(2015)], [])),
    entry("nopey", (["vulgar"], "Rejected before.", [Q(2015)], [])),
]


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        self.path = self.dir / "kaikki.jsonl"
        self.path.write_text("\n".join(json.dumps(e) for e in ENTRIES) + "\n")
        self.known = {("en", "zonk"), ("en", "peterkin"), ("en", "nopey")}

    def run_check(self, **kw):
        return check.check(check.kaikki_senses(self.path, {"en", "fr"}), self.known, **kw)

    def terms(self, rows):
        return [r["term"] for r in rows]

    def test_new_attested_current_words_are_proposed_newest_first(self):
        out = self.run_check()
        self.assertEqual(self.terms(out["candidates"]), ["grunf", "unbirth", "splonk", "merdeux"])
        self.assertEqual(self.terms(out["derogatory_only"]), ["wumble"])  # unkind, not bad language

    def test_suggested_levels_and_hints(self):
        rows = {r["term"]: r for r in self.run_check()["candidates"]}
        self.assertEqual((rows["grunf"]["suggested_level"], rows["grunf"]["categories"]), ("severe", ["slur"]))
        self.assertEqual(rows["splonk"]["suggested_level"], "strong")
        self.assertIn("sexual", rows["splonk"]["categories"])
        self.assertEqual(rows["splonk"]["latest_year"], 2019)
        self.assertEqual(rows["splonk"]["citation"]["ref"], "2019, A. Writer, A Book:")

    def test_what_is_never_proposed(self):
        out = self.run_check()
        proposed = set(self.terms(out["candidates"]))
        for word in ("zonk", "fibblesnark", "hogswaddle", "plonkaroo", "kitter", "snorg", "peterkin", "nopey"):
            self.assertNotIn(word, proposed)
        self.assertEqual(self.terms(out["unattested"]), ["fibblesnark"])   # made up: no quotation
        self.assertEqual(self.terms(out["ambiguous"]), ["kitter"])         # mostly ordinary senses

    def test_limit_and_more(self):
        out = self.run_check(limit=2)
        self.assertEqual(len(out["candidates"]), 2)
        self.assertEqual(out["more"], 2)

    def test_more_quotations_can_be_required(self):
        self.assertEqual(self.terms(self.run_check(min_quotations=2)["candidates"]), ["splonk"])

    def test_known_terms_read_the_list_exceptions_and_rejected(self):
        known = check.known_terms(check.ROOT)
        self.assertIn(("en", "peter"), known)       # data/exceptions/en.txt
        self.assertTrue(any(lang == "fr" for lang, _ in known))  # fr-CA counts as fr too


if __name__ == "__main__":
    unittest.main()
