"""build.py on small made-up sources (never the real lists), and dist/ kept in step with them."""

import csv
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build  # noqa: E402

SURGE = """text,canonical_form_1,canonical_form_2,canonical_form_3,category_1,category_2,category_3,severity_rating,severity_description
zonk,zonk,,,other / general insult,,,1,Mild
zonker,zonk,,,other / general insult,,,1.4,Mild
blarg,blarg,,,sexual anatomy / sexual acts,,,2.8,Severe
quonk,quonk,,,animal references,,,2,Strong
peterkin,peterkin,,,other / general insult,,,1,Mild
"""
DSOJEVIC = [
    {"id": "zonk", "match": "zonk|z0nk", "tags": ["sexual"], "severity": 4, "exceptions": ["*ed"]},
    {"id": "quonk", "match": "quonk", "tags": ["general"], "severity": 3},
    {"id": "snorf", "match": "snorf|sn0rf", "tags": ["shock"], "severity": 3},
    {"id": "wibble wobble", "match": "wibble  wobble", "tags": [], "severity": 1},
]


def rows(text):
    return list(csv.DictReader(io.StringIO(text)))


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        for d in ("sources/surge-ai", "sources/dsojevic", "sources/ldnoobw", "data/exceptions"):
            (self.root / d).mkdir(parents=True)
        (self.root / "sources/SOURCES.json").write_text(json.dumps({
            "surge-ai": {"commit": "s1", "licence": "MIT"}, "dsojevic": {"commit": "d1", "licence": "MIT"},
            "ldnoobw": {"commit": "l1", "licence": "CC-BY-4.0", "files": ["en", "fr", "fr-CA-u-sd-caqc"]}}))
        (self.root / "sources/surge-ai/profanity_en.csv").write_text(SURGE)
        (self.root / "sources/dsojevic/en.json").write_text(json.dumps(DSOJEVIC))
        (self.root / "sources/ldnoobw/en").write_text("Zonk\nfloop\n\n")
        (self.root / "sources/ldnoobw/fr").write_text("merdouille\nzonk\n")
        (self.root / "sources/ldnoobw/fr-CA-u-sd-caqc").write_text("tabarnouille\n")
        (self.root / "data/exceptions/en.txt").write_text("# comment\npeterkin   # a name\nnothere\n")
        (self.root / "data/overrides.csv").write_text("lang,term,level,categories,note\nen,floop,strong,insult,checked\n")
        (self.root / "VERSION").write_text("9.9.9\n")

    def built(self):
        files = build.build(self.root)
        return {(r["lang"], r["term"]): r for r in rows(files["profanity_levels.csv"])}, files

    def test_a_rating_beats_a_default_and_the_stronger_rating_wins(self):
        out, _ = self.built()
        self.assertEqual(out[("en", "zonk")]["level"], "severe")  # Surge mild, dsojevic 4 (rated) -> severe
        self.assertEqual(out[("en", "zonk")]["rating"], "rated")
        self.assertEqual(out[("en", "quonk")]["level"], "strong")  # Surge strong beats dsojevic's default 3
        self.assertEqual(out[("en", "quonk")]["sources"], "surge-ai:strong;dsojevic:strong*")

    def test_a_default_alone_is_kept_as_a_default(self):
        out, _ = self.built()
        self.assertEqual((out[("en", "snorf")]["level"], out[("en", "snorf")]["rating"]), ("strong", "default"))
        self.assertEqual(out[("en", "sn0rf")]["canonical"], "snorf")

    def test_unrated_words_have_no_level(self):
        out, _ = self.built()
        self.assertEqual((out[("fr", "merdouille")]["level"], out[("fr", "merdouille")]["rating"]), ("", "none"))
        self.assertIn(("fr-CA", "tabarnouille"), out)

    def test_categories_are_merged_slugs(self):
        out, _ = self.built()
        self.assertEqual(out[("en", "zonk")]["categories"], "insult;sexual")
        self.assertEqual(out[("en", "quonk")]["categories"], "animal;general")

    def test_terms_are_case_folded_and_spaces_collapsed(self):
        out, _ = self.built()
        self.assertIn("ldnoobw", out[("en", "zonk")]["sources"])  # "Zonk" in LDNOOBW
        self.assertIn(("en", "wibble wobble"), out)
        self.assertEqual(out[("en", "wibble wobble")]["level"], "mild")

    def test_an_override_wins(self):
        out, _ = self.built()
        self.assertEqual((out[("en", "floop")]["level"], out[("en", "floop")]["rating"]), ("strong", "rated"))
        self.assertEqual(out[("en", "floop")]["sources"], "ldnoobw;override")

    def test_exceptions_are_left_out_and_listed(self):
        out, files = self.built()
        self.assertNotIn(("en", "peterkin"), out)
        listed = rows(files["exceptions.csv"])
        self.assertEqual([(r["term"], r["reason"], r["sources"]) for r in listed],
                         [("nothere", "", ""), ("peterkin", "a name", "surge-ai")])

    def test_substring_exceptions_are_kept_for_substring_matchers(self):
        _, files = self.built()
        self.assertEqual(rows(files["substring_exceptions.csv"]), [{"lang": "en", "term": "zonk", "pattern": "*ed", "source": "dsojevic"}])

    def test_stats(self):
        _, files = self.built()
        stats = json.loads(files["stats.json"])
        self.assertEqual(stats["version"], "9.9.9")
        self.assertEqual(stats["sources"]["dsojevic"], {"commit": "d1", "licence": "MIT"})
        self.assertEqual(stats["terms"], sum(v["terms"] for v in stats["languages"].values()))

    def test_unmapped_categories_and_bad_overrides_fail(self):
        (self.root / "sources/dsojevic/en.json").write_text(json.dumps([{"id": "x", "match": "x", "tags": ["mystery"], "severity": 2}]))
        with self.assertRaisesRegex(ValueError, "not mapped"):
            build.build(self.root)
        (self.root / "sources/dsojevic/en.json").write_text("[]")
        (self.root / "data/overrides.csv").write_text("lang,term,level,categories,note\nen,x,awful,,\n")
        with self.assertRaisesRegex(ValueError, "level must be"):
            build.build(self.root)

    def test_the_build_is_deterministic(self):
        self.assertEqual(build.build(self.root), build.build(self.root))


class DistTest(unittest.TestCase):
    def test_dist_matches_the_sources(self):
        self.assertEqual(build.main(["--check"]), 0, "dist/ is out of date: run python3 build.py")


if __name__ == "__main__":
    unittest.main()
