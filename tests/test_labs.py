import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


class TestData(unittest.TestCase):
    def test_ghost_rows_are_complete(self):
        d = load("ghost.json")
        self.assertEqual(len(d["jobs"]), 8)
        for j in d["jobs"]:
            self.assertGreater(j["applied"], 0, j["title"])
            self.assertEqual(j["opened"] + j["untouched"], j["applied"], j["title"])
            self.assertEqual(j["moved"], (j["shortlisted"] + j["rejected"]) > 0, j["title"])
            self.assertIsNotNone(j["days_listed"], j["title"])

    def test_fit_counts_add_up(self):
        s = load("fit.json")["summary"]
        self.assertEqual(s["hidden"] + s["kept"], s["total"])
        self.assertGreater(s["hidden"], 0)
        self.assertGreaterEqual(s["hidden_within_reach"], 1)

    def test_counter_is_inside_the_band(self):
        c = load("counter.json")["counter"]
        self.assertLess(c["band_min_lpa"], c["band_max_lpa"])
        self.assertLessEqual(c["ask_lpa"], c["band_max_lpa"])
        self.assertGreater(c["ask_lpa"], c["candidate_p75_lpa"])

    def test_every_posting_has_five_questions(self):
        d = load("testme.json")
        self.assertEqual(len(d["postings"]), 8)
        for p in d["postings"]:
            self.assertEqual(len(p["questions"]), 5, p["title"])
            for q in p["questions"]:
                self.assertTrue(q["question"].strip(), p["title"])
                self.assertTrue(q["jd_line"].strip(), p["title"])
                self.assertTrue(q["listen_for"].strip(), p["title"])

    def test_fixline_scores_are_sane(self):
        for j in load("fixline.json")["jobs"]:
            self.assertTrue(0 <= j["score"] <= 100, j["title"])
            self.assertGreaterEqual(j["score_after"], j["score"], j["title"])
            self.assertLessEqual(j["score_after"], 100, j["title"])
            self.assertTrue(j["jd_quote"].strip(), j["title"])
            self.assertTrue(j["fix"].strip(), j["title"])


class TestNotice(unittest.TestCase):
    def test_buckets_cover_every_posting(self):
        d = load("notice.json")
        self.assertEqual(sum(b["count"] for b in d["buckets"]), d["postings_read"])
        self.assertEqual(len(d["postings"]), d["postings_read"] - [b for b in d["buckets"] if b["key"] == "not_stated"][0]["count"])

    def test_nothing_is_promoted_without_evidence(self):
        d = load("notice.json")
        for p in d["postings"]:
            self.assertNotEqual(p["bucket"], "not_stated", p["title"])
            self.assertTrue(p["evidence"].strip(), p["title"])

    def test_sixty_plus_means_sixty_plus(self):
        for p in load("notice.json")["postings"]:
            if p["bucket"] in ("60", "90"):
                self.assertGreaterEqual(p["days"], 60, p["title"])

    def test_lexicon_reads_the_common_phrasings(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        from notice import classify
        cases = {
            "Notice Period : Immediate to 30 Days": "30",
            "Notice period : 0 to 60 days": "60",
            "Notice Period : Max 15 Days": "15",
            "Notice Period : Immediate Joiners Only": "immediate",
            "Notice Period : Immediate Joiner / Serving Notice Period": "negotiable",
            "We offer a competitive salary and 30 days of annual leave.": "not_stated",
            "What Success Looks Like in the First 90 Days": "not_stated",
        }
        for text, want in cases.items():
            self.assertEqual(classify(text)["bucket"], want, text)


class TestAnswers(unittest.TestCase):
    def test_bands_cover_every_company_once(self):
        d = load("answers.json")
        self.assertEqual(sum(b["companies"] for b in d["bands"]), d["summary"]["companies"])
        self.assertEqual(d["bands"][0]["shortlisted"], 0)

    def test_top_rows_are_real_counts(self):
        for c in load("answers.json")["top"]:
            self.assertGreaterEqual(c["applications"], 50, c["company"])
            self.assertLessEqual(c["shortlisted"], c["applications"], c["company"])
            self.assertGreater(c["shortlist_pct"], 0, c["company"])


class TestJunior(unittest.TestCase):
    def test_bands_are_ordered_and_gaps_match(self):
        d = load("junior.json")
        bands = d["bands"]
        self.assertEqual([b["label"] for b in bands], ["0 to 1", "2 to 3", "4 to 5", "6 to 8", "9 or more"])
        for b in bands:
            self.assertLess(b["floor_lpa"], b["top_lpa"], b["label"])
            self.assertAlmostEqual(b["gap_lpa"], round(b["floor_lpa"] - b["avg_ask_lpa"], 1), places=1)

    def test_the_bottom_is_the_crowded_band(self):
        bands = load("junior.json")["bands"]
        self.assertEqual(max(bands, key=lambda b: b["avg_apps"])["label"], "0 to 1")
        self.assertEqual(max(bands, key=lambda b: b["candidates_per_posting"])["label"], "0 to 1")


class TestTestbar(unittest.TestCase):
    def test_every_posting_has_questions_and_words(self):
        d = load("testbar.json")
        self.assertEqual(len(d["postings"]), 8)
        for p in d["postings"]:
            self.assertEqual(len(p["questions"]), 5, p["title"])
            self.assertGreaterEqual(len(p["tokens"]), 3, p["title"])

    def test_java_is_not_counted_inside_javascript(self):
        for p in load("testbar.json")["postings"]:
            if "javascript" in p["tokens"]:
                self.assertNotIn("java", p["tokens"], p["title"])


class TestPages(unittest.TestCase):
    pages = ["index.html", "ghost.html", "fixline.html", "fit.html", "counter.html", "testme.html",
             "notice.html", "answers.html", "junior.html", "testbar.html"]
    scripted = {"junior.html", "testbar.html"}

    def read(self, name):
        with open(os.path.join(DOCS, name), encoding="utf-8") as f:
            return f.read()

    def test_every_page_exists_and_names_its_data(self):
        for name in self.pages:
            html = self.read(name)
            self.assertIn("Real hirist MCP data", html, name)
            self.assertIn("fictional", html, name)

    def test_no_key_and_no_external_script(self):
        for name in self.pages:
            html = self.read(name)
            self.assertNotRegex(html, r'<script[^>]+src="http', name)
            if name not in self.scripted:
                self.assertNotIn("<script", html, name)
            self.assertNotRegex(html, r"fetch\(|XMLHttpRequest|import\s*\(", name)
            self.assertNotIn("HIRIST_TOKEN", html, name)
            self.assertNotRegex(html, r"(?i)(api[_-]?key|token)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{12,}", name)

    def test_no_em_dashes(self):
        for name in self.pages:
            self.assertNotIn("\u2014", self.read(name), name)

    def test_rebuild_is_identical(self):
        before = {n: self.read(n) for n in self.pages}
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build.py")],
                       cwd=ROOT, check=True, capture_output=True)
        after = {n: self.read(n) for n in self.pages}
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
