#!/usr/bin/env python3
"""The interview question bank (D-0109): one practice question per exit criterion of the weeks taught.

Source of truth is `harness/interview/week-NN.json`, one file per week, each a JSON list of entries:

    {"id": "qc2.sql.R07", "q": "...?", "points": ["...", "..."], "followUp": "...?"}

- `id` is an exit-criterion id (harness/exit_criteria.py, positional). An entry lives in the file of a
  week whose plan maps the criterion to one of its days (`## Exit criteria map`; the same reading as
  build_exit_pages.coverage()). A criterion no plan maps may sit in any week of its group.
- `q` is the question as an interviewer asks it; `points` is what a good answer covers; `followUp` is
  optional.
- Scope is implied by the files: a group is in the bank when at least one of its weeks has a file, and
  then every criterion of the group needs exactly one entry. No file for a week means nothing of that
  week is in the bank.

The learner page docs/interview/index.html is GENERATED from this by harness/build_interview.py.
Bars live in harness/metrics.json `interview`. Stdlib only.

Usage:
    python harness/interview_bank.py check          # exit 1 on any problem
    python harness/interview_bank.py stats          # entries per week, group and tier
    python harness/interview_bank.py show <week>    # the week's entries, readable
    python harness/interview_bank.py todo <week>    # the criteria the week's file must answer, with their days
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_index as bi  # noqa: E402
import exit_criteria as ec  # noqa: E402

ROOT = bi.ROOT
BANK = ROOT / "harness" / "interview"
FILE_RE = re.compile(r"^week-(\d\d)\.json$")
KEYS = {"id", "q", "points", "followUp"}
MARKER_RE = re.compile(r"\b(TBD|OWED)\b")


def metrics() -> dict:
    return json.loads((ROOT / "harness" / "metrics.json").read_text(encoding="utf-8"))


def bank_files(bank: Path = BANK) -> dict[int, Path]:
    """week number -> file, for every week-NN.json present."""
    out = {}
    if bank.is_dir():
        for p in sorted(bank.glob("week-*.json")):
            m = FILE_RE.match(p.name)
            if m:
                out[int(m.group(1))] = p
    return out


def read_file(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError(f"{path.name}: top level must be a list")
    return data


def groups_in_scope(cur: dict, weeks: set[int]) -> list[dict]:
    """Published groups with at least one week in the bank."""
    return [g for g in ec.load_groups(cur) if g["exists"] and weeks & set(g["weeks"])]


def home_weeks(group: dict, cur: dict) -> dict[str, list[dict]]:
    """criterion id -> the days that teach it (build_exit_pages.coverage), every criterion present."""
    import build_exit_pages  # lazy: it imports site_pages, which imports build_index
    cover = build_exit_pages.coverage(group, cur)
    return {c["id"]: cover.get(c["id"], []) for c in group["criteria"]}


def load(cur: dict | None = None, bank: Path = BANK) -> list[dict]:
    """Every valid-looking entry joined with its criterion, in group, section and row order.

    Entries with an unknown id are dropped here (check() reports them). Each item:
    {id, q, points, followUp, week, tier, text, section, sectionSlug, group, groupLabel, stem, covers}.
    """
    cur = cur or bi.load_curriculum()
    files = bank_files(bank)
    by_id: dict[str, dict] = {}
    for wn, path in files.items():
        for e in read_file(path):
            if isinstance(e, dict) and isinstance(e.get("id"), str) and e["id"] not in by_id:
                by_id[e["id"]] = dict(e, week=wn)
    out = []
    for g in groups_in_scope(cur, set(files)):
        covers = home_weeks(g, cur)
        stem = Path(g["source"]).stem
        for c in g["criteria"]:
            e = by_id.get(c["id"])
            if e is None:
                continue
            out.append({"id": c["id"], "q": str(e.get("q", "")), "points": [str(p) for p in e.get("points") or []],
                        "followUp": str(e.get("followUp") or ""), "week": e["week"], "tier": c["tier"], "text": c["text"],
                        "section": c["section"], "sectionSlug": c["sectionSlug"], "group": g["id"],
                        "groupLabel": g["label"], "stem": stem, "covers": covers.get(c["id"], [])})
    return out


def _words(s: str) -> int:
    return len(s.split())


def _text_problems(where: str, label: str, text: str, cap: int, banned: list[str], stock: list[str]) -> list[str]:
    out = []
    if not text.strip():
        return [f"{where}: {label} is empty"]
    if text != text.strip() or "\n" in text:
        out.append(f"{where}: {label} has stray whitespace or a line break")
    if _words(text) > cap:
        out.append(f"{where}: {label} is {_words(text)} words (max {cap})")
    low = text.lower()
    for ph in banned:
        # whole words only: "in class" must not match "in classic"
        if re.search(rf"(?<![a-z]){re.escape(ph.lower())}(?![a-z])", low):
            out.append(f'{where}: {label} contains the phrase "{ph}"')
    # A CamelCase token is a code name (RobustScaler), never prose: only plain words are held to the list.
    words = {t.lower() for t in re.findall(r"[A-Za-z]+", text) if not re.search(r"[a-z][A-Z]", t)}
    for w in stock:
        if any(t.startswith(w.lower()) for t in words):
            out.append(f'{where}: {label} uses the stock word "{w}"')
    if "—" in text:
        out.append(f"{where}: {label} uses an em dash")
    if MARKER_RE.search(text):
        out.append(f"{where}: {label} carries a TBD/OWED marker")
    return out


def check(cur: dict | None = None, bank: Path = BANK) -> list[str]:
    """Every problem with the bank files, one per line; [] when the bank is complete and within the bars."""
    cur = cur or bi.load_curriculum()
    m = metrics()
    bars = m.get("interview") or {}
    notes = m.get("notes") or {}
    banned = list(notes.get("deliveryPhrases") or []) + list(notes.get("assumptionPhrases") or [])
    stock = list(bars.get("stockWords") or [])
    files = bank_files(bank)
    problems: list[str] = []
    if not files:
        return [f"{bank.as_posix()}/ holds no week-NN.json file"]
    all_groups = ec.load_groups(cur)
    known_weeks = {w for g in all_groups if g["exists"] for w in g["weeks"]}
    scope = groups_in_scope(cur, set(files))
    crit: dict[str, dict] = {}
    covers: dict[str, list[dict]] = {}
    group_of: dict[str, dict] = {}
    for g in scope:
        covers.update(home_weeks(g, cur))
        for c in g["criteria"]:
            crit[c["id"]] = c
            group_of[c["id"]] = g
    seen: dict[str, str] = {}
    for wn, path in files.items():
        name = path.name
        if wn not in known_weeks:
            problems.append(f"{name}: week {wn} belongs to no published exit-criteria group")
            continue
        try:
            entries = read_file(path)
        except (ValueError, json.JSONDecodeError) as err:
            problems.append(f"{name}: {err}")
            continue
        for i, e in enumerate(entries):
            if not isinstance(e, dict) or not isinstance(e.get("id"), str):
                problems.append(f"{name}[{i}]: not an object with a string id")
                continue
            cid = e["id"]
            where = f"{name} {cid}"
            extra = set(e) - KEYS
            if extra:
                problems.append(f"{where}: unknown key(s) {sorted(extra)}")
            if cid not in crit:
                problems.append(f"{where}: no such exit criterion in the bank's groups")
                continue
            if cid in seen:
                problems.append(f"{where}: duplicate (also in {seen[cid]})")
                continue
            seen[cid] = name
            weeks_ok = {c["week"] for c in covers.get(cid, [])} or set(group_of[cid]["weeks"])
            if wn not in weeks_ok:
                problems.append(f"{where}: taught in week {sorted(weeks_ok)}, not week {wn}")
            q = e.get("q")
            if not isinstance(q, str):
                problems.append(f"{where}: q must be a string")
            else:
                problems += _text_problems(where, "q", q, bars.get("qWordsMax", 40), banned, stock)
            pts = e.get("points")
            if not isinstance(pts, list) or not all(isinstance(p, str) for p in pts):
                problems.append(f"{where}: points must be a list of strings")
            else:
                lo, hi = bars.get("pointsMin", 2), bars.get("pointsMax", 5)
                if not lo <= len(pts) <= hi:
                    problems.append(f"{where}: {len(pts)} points (want {lo}..{hi})")
                for k, p in enumerate(pts, 1):
                    problems += _text_problems(where, f"point {k}", p, bars.get("pointWordsMax", 35), banned, stock)
            fu = e.get("followUp")
            if fu is not None:
                if not isinstance(fu, str):
                    problems.append(f"{where}: followUp must be a string")
                else:
                    problems += _text_problems(where, "followUp", fu, bars.get("followUpWordsMax", 30), banned, stock)
    for cid, c in crit.items():
        if cid in seen:
            continue
        weeks_ok = {x["week"] for x in covers.get(cid, [])} or set(group_of[cid]["weeks"])
        if weeks_ok & set(files):
            problems.append(f"week-{min(weeks_ok & set(files)):02d}.json: no entry for {cid} ({c['tier']})")
        else:
            problems.append(f"{cid} ({c['tier']}): its week {sorted(weeks_ok)} has no bank file")
    return problems


def todo(week_no: int, cur: dict | None = None) -> list[dict]:
    """The criteria week `week_no`'s file must answer: {id, tier, section, text, days:[{dayId, title, rel, notesStep}]}."""
    cur = cur or bi.load_curriculum()
    g = ec.group_for_week(week_no, cur)
    if g is None or not g["exists"]:
        return []
    covers = home_weeks(g, cur)
    out = []
    for c in g["criteria"]:
        cv = covers.get(c["id"], [])
        weeks = [x["week"] for x in cv]
        home = weeks[0] if weeks else g["weeks"][0]
        if home != week_no:
            continue
        out.append({"id": c["id"], "tier": c["tier"], "section": c["section"], "text": c["text"],
                    "days": [{"dayId": x["dayId"], "title": x["title"], "rel": x["rel"], "notesStep": x.get("notesStep", "")}
                             for x in cv if x["week"] == week_no]})
    return out


# ---------------------------------------------------------------- CLI
def _cmd_stats() -> int:
    items = load()
    print(f"{len(items)} entries")
    for key, label in (("week", "week"), ("group", "group"), ("tier", "tier")):
        counts: dict = {}
        for it in items:
            counts[it[key]] = counts.get(it[key], 0) + 1
        print(f"  by {label}: " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items(), key=lambda kv: str(kv[0]))))
    return 0


def _cmd_show(week: str) -> int:
    wn = int(week)
    for it in load():
        if it["week"] != wn:
            continue
        print(f"{it['id']} [{it['tier']}] {it['text']}")
        print(f"  Q: {it['q']}")
        for p in it["points"]:
            print(f"   - {p}")
        if it["followUp"]:
            print(f"  Follow-up: {it['followUp']}")
        print()
    return 0


def main(argv: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass
    cmd = argv[0] if argv else "check"
    if cmd == "check":
        problems = check()
        for p in problems:
            print(p, file=sys.stderr)
        if problems:
            print(f"{len(problems)} problem(s)", file=sys.stderr)
            return 1
        print(f"interview bank OK ({len(load())} entries)")
        return 0
    if cmd == "stats":
        return _cmd_stats()
    if cmd == "show" and len(argv) == 2:
        return _cmd_show(argv[1])
    if cmd == "todo" and len(argv) == 2:
        print(json.dumps(todo(int(argv[1])), indent=1, ensure_ascii=False))
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
