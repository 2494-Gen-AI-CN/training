"""The interview question bank and its page (D-0109): complete, within the bars, generated, in sync, linked."""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import ALLOWED_JS, DOCS, FORBIDDEN_RE, HARNESS, ParsedPage, curriculum, metrics

sys.path.insert(0, str(HARNESS))
import build_index  # noqa: E402
import build_interview  # noqa: E402
import exit_criteria  # noqa: E402
import interview_bank as ib  # noqa: E402

OUT = DOCS / "interview"
PAGE = OUT / "index.html"
JS = DOCS / "assets" / "js" / "interview.js"
ISO_RE = re.compile(r"20\d\d-\d\d-\d\d")


def _scope() -> list[dict]:
    return ib.groups_in_scope(curriculum(), set(ib.bank_files()))


class BankTests(unittest.TestCase):
    def test_bank_passes_its_own_check(self):
        self.assertEqual([], ib.check())

    def test_one_entry_per_criterion_of_every_group_in_the_bank(self):
        want = [c["id"] for g in _scope() for c in g["criteria"]]
        got = [it["id"] for it in ib.load()]
        self.assertTrue(want)
        self.assertEqual(want, got, "every criterion once, in group, section and row order")

    def test_every_week_of_a_group_in_the_bank_has_a_file(self):
        files = set(ib.bank_files())
        for g in _scope():
            self.assertLessEqual(set(g["weeks"]), files, g["id"])

    def test_files_hold_only_the_documented_keys(self):
        for wn, path in ib.bank_files().items():
            for e in json.loads(path.read_text(encoding="utf-8")):
                self.assertLessEqual(set(e), ib.KEYS, f"{path.name} {e.get('id')}")

    def test_todo_partitions_the_groups(self):
        cur = curriculum()
        for g in _scope():
            ids = [t["id"] for wn in g["weeks"] for t in ib.todo(wn, cur)]
            self.assertEqual(sorted(c["id"] for c in g["criteria"]), sorted(ids), g["id"])


class CheckTests(unittest.TestCase):
    """interview_bank.check() against a throwaway bank folder."""

    def _check(self, entries) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            bank = Path(tmp)
            (bank / "week-03.json").write_text(json.dumps(entries), encoding="utf-8")
            return ib.check(bank=bank)

    def setUp(self):
        self.todo = ib.todo(3)
        self.good = [{"id": t["id"], "q": "What is it for?", "points": ["It stores rows.", "It has columns."]} for t in self.todo]

    def test_a_complete_file_is_clean(self):
        self.assertEqual([], self._check(self.good))

    def test_missing_entry(self):
        problems = self._check(self.good[1:])
        self.assertEqual(1, len(problems))
        self.assertIn(f"no entry for {self.todo[0]['id']}", problems[0])

    def test_duplicate_and_unknown_ids(self):
        problems = self._check(self.good + [dict(self.good[0]), {"id": "qc2.sql.R99", "q": "Q?", "points": ["a", "b"]}])
        self.assertTrue(any("duplicate" in p for p in problems))
        self.assertTrue(any("no such exit criterion" in p for p in problems))

    def test_bars_and_wording(self):
        bars = metrics()["interview"]
        cases = {
            "points (want": dict(self.good[0], points=["only one"]),
            "q is": dict(self.good[0], q=" ".join(["word"] * (bars["qWordsMax"] + 1))),
            "point 1 is": dict(self.good[0], points=[" ".join(["word"] * (bars["pointWordsMax"] + 1)), "b"]),
            'the phrase "in class"': dict(self.good[0], q="What did we cover in class?"),
            'the phrase "you already"': dict(self.good[0], points=["As you already saw, rows.", "b"]),
            "stock word": dict(self.good[0], points=["A robust design.", "b"]),
            "em dash": dict(self.good[0], q="Keys — what are they?"),
            "unknown key": dict(self.good[0], answer="x"),
            "followUp is empty": dict(self.good[0], followUp=" "),
        }
        for needle, entry in cases.items():
            with self.subTest(needle=needle):
                problems = self._check([entry] + self.good[1:])
                self.assertTrue(any(needle in p for p in problems), problems)

    def test_entry_in_the_wrong_week(self):
        with tempfile.TemporaryDirectory() as tmp:
            bank = Path(tmp)
            (bank / "week-03.json").write_text(json.dumps(self.good), encoding="utf-8")
            other = ib.todo(1)[0]
            (bank / "week-02.json").write_text(json.dumps([{"id": other["id"], "q": "Q?", "points": ["a", "b"]}]), encoding="utf-8")
            problems = ib.check(bank=bank)
        self.assertTrue(any("not week 2" in p for p in problems), problems[:5])


class SyncTests(unittest.TestCase):
    def test_page_is_in_sync_with_the_builder(self):
        self.assertEqual([], build_interview.check())

    def test_expected_files(self):
        self.assertEqual({"index.html"}, {p.name for p in build_interview.expected()})
        self.assertEqual({"index.html"}, {p.name for p in OUT.glob("*.html")})

    def test_hooks(self):
        src = (HARNESS / "build_index.py").read_text(encoding="utf-8")
        self.assertIn("build_interview.build(", src)
        self.assertIn("build_interview.check(", src)
        self.assertIn("build_interview.check(", (HARNESS / "drift_check.py").read_text(encoding="utf-8"))
        self.assertIn("interview.js", (DOCS / "bump-css.sh").read_text(encoding="utf-8"))
        self.assertIn("interview.js", ALLOWED_JS)

    def test_site_index_links_the_page(self):
        page = ParsedPage(DOCS / "index.html")
        nav = [a for a in page.root.find_all("a", "topnav") if a.text().strip() == "Interview practice"]
        self.assertEqual(1, len(nav))
        self.assertEqual("interview/index.html", nav[0].attrs.get("href"))
        rail = [a for a in page.root.find("div", "friday-rituals").find_all("a", "fr-btn") if a.attrs.get("href") == "interview/index.html"]
        self.assertEqual(1, len(rail))

    def test_exit_index_points_at_the_page(self):
        page = ParsedPage(DOCS / "exit-criteria" / "index.html")
        links = [a for a in page.root.find_all("a") if a.attrs.get("href") == "../interview/index.html" and "topnav" not in a.classes()]
        self.assertEqual(1, len(links))


class PageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = ParsedPage(PAGE)
        cls.items = ib.load()

    def test_chrome(self):
        page, r = self.page, self.page.root
        self.assertEqual(["theme.js", "interview.js"], page.script_srcs)
        self.assertEqual("", page.embedded_js.strip(), "no inline script: the behaviour is interview.js")
        nav = [a for a in r.find_all("a", "topnav") if a.text().strip() == "Interview practice"]
        self.assertEqual(1, len(nav))
        self.assertEqual("index.html", nav[0].attrs.get("href"))
        self.assertEqual("Interview practice", r.find("h1").text().strip())
        self.assertIsNone(r.find(class_name="reading2col"))
        self.assertIsNone(FORBIDDEN_RE.search(page.raw), FORBIDDEN_RE.search(page.raw))
        self.assertNotRegex(page.raw, r"<html[^>]*\bdata-view")
        self.assertNotRegex(page.raw, r"<html[^>]*\bdata-theme")
        # A question may quote a date as data (a ticket opened on a day); the page's own text never carries one.
        chrome = r.find("div", "lede").text() + r.find("section", id="how").text()
        self.assertIsNone(ISO_RE.search(chrome), "no hand-typed date in the page's own text")
        v = re.search(r'style\.css\?v=([^"]+)', (DOCS / "index.html").read_text(encoding="utf-8")).group(1)
        self.assertIn(f"style.css?v={v}", page.raw)
        for word in ("TBD", "OWED"):
            self.assertNotRegex(page.raw, rf"\b{word}\b")
        self.assertNotRegex(page.raw, r"(?i)\bpending\b|blocked until")

    def test_one_card_per_entry(self):
        bars = metrics()["interview"]
        cards = self.page.root.find_all("div", "iv-q")
        self.assertEqual([it["id"] for it in self.items], [c.attrs.get("id") for c in cards])
        for it, card in zip(self.items, cards):
            with self.subTest(id=it["id"]):
                self.assertEqual(str(it["week"]), card.attrs.get("data-week"))
                self.assertEqual(f"{it['group']}.{it['sectionSlug']}", card.attrs.get("data-topic"))
                self.assertEqual(it["tier"], card.attrs.get("data-tier"))
                self.assertEqual(it["q"], card.find("p", "iv-ask").text())
                det = card.find("details", "iv-ans")
                self.assertNotIn("open", det.attrs, "answers start closed")
                lis = det.find_all("li")
                self.assertEqual(it["points"], [li.text() for li in lis])
                self.assertTrue(bars["pointsMin"] <= len(lis) <= bars["pointsMax"])
                self.assertEqual(bool(it["followUp"]), det.find("p", "iv-fu") is not None)
                self.assertEqual(["got", "shaky", "missed"], [b.attrs.get("data-mark") for b in card.find_all("button", "iv-mark")])

    def test_filter_options_match_the_cards(self):
        r = self.page.root
        weeks = [o.attrs["value"] for o in r.find("select", id="iv-f-week").find_all("option") if o.attrs["value"]]
        self.assertEqual(sorted({str(it["week"]) for it in self.items}, key=int), weeks)
        topics = [o.attrs["value"] for o in r.find("select", id="iv-f-topic").find_all("option") if o.attrs["value"]]
        self.assertEqual(sorted({f"{it['group']}.{it['sectionSlug']}" for it in self.items}), sorted(topics))
        for t in topics:
            self.assertIsNotNone(r.find("h3", id=t), t)

    def test_links(self):
        cur = curriculum()
        live = {}
        for w in cur["weeks"]:
            for d in build_index.teaching_days(w):
                live[f"{w['dir']}/{d['slug']}"] = d.get("status")
        bank_weeks = set(ib.bank_files())
        exit_ids: dict[str, set[str]] = {}
        for href in self.page.hrefs():
            if href.startswith("http"):
                self.assertTrue(href.startswith("https://github.com/"), f"no external origin but GitHub: {href}")
                continue
            if href.startswith("#"):
                continue
            path, _, frag = href.split("?")[0].partition("#")
            target = (PAGE.parent / path).resolve()
            self.assertTrue(target.is_file(), f"broken relative link {href}")
            if href.startswith("../weeks/"):
                rel = path[len("../weeks/"):-len(".html")]
                self.assertEqual("live", live.get(rel), f"{href} links a day that is not live")
                self.assertIn(int(rel[5:7]), bank_weeks, f"{href} links a week outside the bank")
            if href.startswith("../exit-criteria/") and frag:
                if path not in exit_ids:
                    exit_ids[path] = {e.attrs["id"] for e in ParsedPage(target).root.find_all("tr") if e.attrs.get("id")}
                self.assertIn(frag, exit_ids[path], href)
        self.assertNotIn("projects/", "".join(a.attrs.get("href", "") for a in self.page.root.find_all("a") if "topnav" not in a.classes()))

    def test_no_week_outside_the_bank_is_named(self):
        last = max(ib.bank_files())
        groups = exit_criteria.load_groups(curriculum())
        later = [g["id"] for g in groups if min(g["weeks"]) > last]
        for gid in later:
            self.assertNotIn(f'"{gid}.', self.page.raw, f"{gid} is outside the bank")


class ScriptTests(unittest.TestCase):
    def setUp(self):
        self.js = JS.read_text(encoding="utf-8")

    def test_storage_and_origins(self):
        self.assertIn('"tc_interview"', self.js)
        self.assertIn("localStorage", self.js)
        self.assertIn("try", self.js)
        self.assertNotRegex(self.js, r"https?://|fetch\(|XMLHttpRequest|innerHTML")

    def test_every_id_the_script_looks_up_is_on_the_page(self):
        page = ParsedPage(PAGE)
        ids = set(re.findall(r'\$\("([a-z-]+)"\)', self.js))
        self.assertGreaterEqual(len(ids), 8)
        for i in sorted(ids):
            self.assertIsNotNone(page.root.find(id=i), f"#{i} is used by interview.js but missing from the page")

    def test_marks_match_the_page(self):
        self.assertEqual([k for k, _ in build_interview.MARKS], re.findall(r"(\w+): \"", self.js.split("const MARKS = {")[1].split("}")[0]))


if __name__ == "__main__":
    unittest.main()
