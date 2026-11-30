#!/usr/bin/env python3
"""Generate the learner-facing interview practice page docs/interview/index.html (D-0109).

One page: every entry of the interview bank (harness/interview/week-NN.json, read and joined with its
exit criterion by harness/interview_bank.py), grouped by exit-criteria group and section. Each question
is a card with its tier, its criterion id (a link to the row on the exit-criteria page), the day of notes
that teaches it (linked only while that day is `live`, the same rule as docs/index.html) and the points
a good answer covers behind a <details>, so the page reads without JavaScript.

docs/assets/js/interview.js adds the filters, the self-marks (localStorage `tc_interview`, no backend)
and the mock-interview round. The page is committed and never hand-edited: build_index.py rebuilds it,
`--check` is the sync test (also inside build_index.py --check and drift_check.py).

Usage:
    python harness/build_interview.py          # (re)write docs/interview/index.html
    python harness/build_interview.py --check  # exit 1 when the bank has a problem or the page is stale
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_index as bi  # noqa: E402
import interview_bank as ib  # noqa: E402
import site_pages  # noqa: E402
from site_pages import esc, load_config, version  # noqa: E402

ROOT = bi.ROOT
REBUILD_CMD = "python harness/build_interview.py"
TIER_CLASS = {"Required": "req", "Preferred": "pref", "Stretch": "str"}
TIERS = ("Required", "Preferred", "Stretch")
MARKS = (("got", "Got it"), ("shaky", "Shaky"), ("missed", "Missed"))

CSS = """
  .iv-main { padding-top: 0; }
  .iv-page { max-width: 900px; margin: 0 auto; padding-top: 30px; padding-bottom: 60px; }
  .iv-page .lede { max-width: none; margin: 0 0 10px; }
  .iv-page .lede h1 { font-size: 40px; line-height: 1.1; margin: 0 0 10px; letter-spacing: -.5px; }
  .iv-page .lede .meta { display: flex; gap: 14px 18px; flex-wrap: wrap; align-items: center; color: var(--ink-soft); font-size: 15px; }
  .iv-page .lede .meta b { color: var(--ink); }
  .iv-page .lede p { font-size: 17.5px; line-height: 1.6; color: var(--ink-soft); margin: 14px 0 0; }
  .iv-page .step { opacity: 1; min-height: 0; justify-content: flex-start; padding: 30px 0 10px; border-left: 0; margin-left: 0; padding-left: 0; }
  .iv-page [id] { scroll-margin-top: 72px; }
  .iv-page .step h2 { font-size: 28px; line-height: 1.15; margin: 6px 0 12px; }
  .iv-page .step h3 { font-size: 19px; line-height: 1.3; margin: 26px 0 10px; }
  .iv-page .step p, .iv-page .step li { font-size: 16px; line-height: 1.6; }
  .iv-page .step ol { padding-left: 22px; color: var(--ink-soft); margin: 0 0 12px; }
  .iv-tier { display: inline-block; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; padding: 2px 8px; border-radius: 20px; border: 1px solid var(--line); white-space: nowrap; vertical-align: middle; }
  .iv-tier.req { color: var(--good-ink); border-color: var(--good-line); background: var(--good-soft); }
  .iv-tier.pref { color: var(--info); border-color: var(--info-line); background: var(--info-soft); }
  .iv-tier.str { color: var(--warn-ink); border-color: var(--warn-line); background: var(--warn-soft); }
  .iv-legend { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; margin: 16px 0 0; font-size: 14px; color: var(--ink-soft); }
  .iv-tools { border: 1px solid var(--line); border-radius: 12px; background: var(--surface-2); padding: 14px 16px; margin: 22px 0 0; }
  .iv-row { display: flex; gap: 10px 14px; flex-wrap: wrap; align-items: flex-end; }
  .iv-row + .iv-row { margin-top: 12px; padding-top: 12px; border-top: 1px solid var(--line); }
  .iv-tools label { display: flex; flex-direction: column; gap: 4px; font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: .06em; color: var(--ink-soft); }
  .iv-tools select { font: inherit; font-size: 15px; font-weight: 400; text-transform: none; letter-spacing: 0; padding: 6px 8px; border: 1px solid var(--line); border-radius: 8px; background: var(--surface); color: var(--ink); max-width: 100%; }
  .iv-btn { font: inherit; font-size: 14px; font-weight: 600; padding: 7px 14px; border-radius: 8px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); cursor: pointer; }
  .iv-btn:hover { border-color: var(--accent); color: var(--accent); }
  .iv-btn.primary { background: var(--accent); border-color: var(--accent); color: #fff; }
  .iv-btn.primary:hover { color: #fff; filter: brightness(1.08); }
  .iv-btn:disabled { opacity: .45; cursor: default; filter: none; }
  .iv-shown { font-size: 14px; color: var(--ink-soft); margin-left: auto; align-self: center; }
  .iv-q { border: 1px solid var(--line); border-radius: 12px; background: var(--surface); padding: 14px 16px; margin: 0 0 12px; border-left: 4px solid var(--line); }
  .iv-q[data-mark="got"] { border-left-color: var(--good-ink); }
  .iv-q[data-mark="shaky"] { border-left-color: var(--warn-ink); }
  .iv-q[data-mark="missed"] { border-left-color: var(--bad); }
  .iv-q:target { box-shadow: 0 0 0 2px var(--accent); }
  .iv-head { display: flex; gap: 8px 12px; flex-wrap: wrap; align-items: center; font-size: 13px; color: var(--ink-soft); }
  .iv-head code { font-family: var(--mono); font-size: 12px; background: var(--code-bg); padding: 1px 5px; border-radius: 4px; }
  .iv-head a { color: var(--accent); text-decoration: none; }
  .iv-head a:hover { text-decoration: underline; }
  .iv-page .iv-ask { font-size: 18px; line-height: 1.5; color: var(--ink); font-weight: 600; margin: 10px 0 10px; }
  .iv-ans summary { cursor: pointer; font-size: 14px; font-weight: 600; color: var(--accent); }
  .iv-ans ul { margin: 10px 0 6px; padding-left: 22px; }
  .iv-ans li { margin: 0 0 5px; color: var(--ink); }
  .iv-page .iv-fu { font-size: 15px; color: var(--ink-soft); margin: 8px 0 0; }
  .iv-marks { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; margin-top: 12px; font-size: 13px; color: var(--ink-soft); }
  .iv-mark { font: inherit; font-size: 13px; font-weight: 600; padding: 4px 12px; border-radius: 20px; border: 1px solid var(--line); background: var(--surface); color: var(--ink-soft); cursor: pointer; }
  .iv-mark:hover { border-color: var(--accent); }
  .iv-mark[aria-pressed="true"][data-mark="got"] { background: var(--good-soft); border-color: var(--good-line); color: var(--good-ink); }
  .iv-mark[aria-pressed="true"][data-mark="shaky"] { background: var(--warn-soft); border-color: var(--warn-line); color: var(--warn-ink); }
  .iv-mark[aria-pressed="true"][data-mark="missed"] { background: var(--bad-soft); border-color: var(--bad-line); color: var(--bad-ink); }
  .iv-page .ritual { cursor: pointer; font: inherit; font-size: 12px; font-weight: 600; background: var(--surface); color: var(--ink-soft); }
  .iv-page button.ritual:hover { color: var(--accent); border-color: var(--accent); }
  .iv-empty { color: var(--ink-soft); font-size: 16px; margin: 24px 0; }
  .iv-mock { border: 1px solid var(--accent-line, var(--line)); border-radius: 14px; background: var(--surface); padding: 22px 22px 20px; margin: 26px 0 0; }
  .iv-mock .iv-step { font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: .08em; color: var(--ink-soft); }
  .iv-page .iv-mock .iv-ask { font-size: 24px; line-height: 1.35; margin: 14px 0 16px; }
  .iv-mock ul { padding-left: 22px; margin: 12px 0; font-size: 16.5px; line-height: 1.6; }
  .iv-mock .iv-row { margin-top: 16px; border-top: 0; padding-top: 0; }
  .iv-mock h2 { font-size: 24px; margin: 0 0 8px; }
  .iv-mock ol { padding-left: 22px; font-size: 16px; line-height: 1.6; }
  .iv-mock ol li { margin: 0 0 8px; }
  .iv-mocking .iv-bank, .iv-mocking .iv-tools { display: none; }
  [hidden] { display: none !important; }
  @media (max-width: 700px) { .iv-page .lede h1 { font-size: 30px; } .iv-page .iv-mock .iv-ask { font-size: 20px; } .iv-shown { margin-left: 0; } }
"""


def tier_pill(tier: str) -> str:
    return f'<span class="iv-tier {TIER_CLASS.get(tier, "")}">{esc(tier)}</span>'


def _short_day(c: dict) -> str:
    return f"Week {c['week']}, day {c['day']}"


def _card(it: dict) -> str:
    days = []
    for c in it["covers"]:
        label = f"{_short_day(c)}: {esc(c['title'])}"
        days.append(f'<a href="../weeks/{esc(c["rel"])}.html">{label}</a>' if c["live"] else f"<span>{label}</span>")
    taught = f'<span class="iv-day">Taught on {", ".join(days)}</span>' if days else ""
    points = "\n".join(f"            <li>{esc(p)}</li>" for p in it["points"])
    follow = f'\n          <p class="iv-fu"><b>A follow-up to expect:</b> {esc(it["followUp"])}</p>' if it["followUp"] else ""
    marks = "".join(f'<button type="button" class="iv-mark" data-mark="{k}" aria-pressed="false">{label}</button>' for k, label in MARKS)
    return f"""      <div class="iv-q" id="{esc(it["id"])}" data-week="{it["week"]}" data-topic="{esc(it["group"])}.{esc(it["sectionSlug"])}" data-tier="{esc(it["tier"])}">
        <div class="iv-head">
          {tier_pill(it["tier"])}
          <a href="../exit-criteria/{esc(it["stem"])}.html#{esc(it["id"])}" title="{esc(it["text"])}"><code>{esc(it["id"])}</code></a>
          {taught}
        </div>
        <p class="iv-ask">{esc(it["q"])}</p>
        <details class="iv-ans">
          <summary>A good answer covers</summary>
          <ul>
{points}
          </ul>{follow}
        </details>
        <div class="iv-marks" hidden><span>How did it go?</span>{marks}</div>
      </div>"""


def render(items: list[dict], cfg: dict, v: str) -> str:
    total = len(items)
    weeks = sorted({it["week"] for it in items})
    topics: list[tuple[str, str]] = []
    for it in items:
        t = (f"{it['group']}.{it['sectionSlug']}", it["section"])
        if t not in topics:
            topics.append(t)
    week_opts = "".join(f'<option value="{w}">Week {w}</option>' for w in weeks)
    topic_opts = "".join(f'<option value="{esc(k)}">{esc(name)}</option>' for k, name in topics)
    tier_opts = "".join(f'<option value="{t}">{t}</option>' for t in TIERS)
    span = f"weeks {weeks[0]} to {weeks[-1]}" if len(weeks) > 1 else (f"week {weeks[0]}" if weeks else "the course")
    out = [f"""    <div class="lede">
      <h1>Interview practice</h1>
      <div class="meta">
        <span><b>{total}</b> questions</span>
        <span>{esc(span[0].upper() + span[1:])}</span>
        <span id="iv-count" hidden></span>
        <button type="button" id="iv-reset" class="ritual" hidden>Clear my marks</button>
      </div>
      <p>One practice question for every row of the <a href="../exit-criteria/index.html">exit criteria</a> of {esc(span)}.
      These are not the questions an interviewer will ask. They are the same ground, asked one way, so that explaining
      each idea out loud is something you have already done once.</p>
      <div class="iv-legend">
        {tier_pill("Required")} <span>expected of everyone</span>
        {tier_pill("Preferred")} <span>expected of a strong learner</span>
        {tier_pill("Stretch")} <span>beyond the course</span>
      </div>
    </div>

    <section class="step" id="how">
      <div class="tag">How to use it</div>
      <h2>Say the answer before you open it</h2>
      <ol>
        <li>Read the question and answer it out loud, in full sentences, as you would to a person.</li>
        <li>Open "A good answer covers" and compare. The points are what to hit, in your own words, not a script to memorise.</li>
        <li>Mark how it went. Marks are saved in this browser only, so they are yours to clear and redo.</li>
        <li>For anything shaky or missed, follow the link to the day of notes that teaches it, then try the question again later.</li>
      </ol>
      <div class="iv-tools" id="iv-tools" hidden>
        <div class="iv-row">
          <label>Week <select id="iv-f-week"><option value="">All weeks</option>{week_opts}</select></label>
          <label>Topic <select id="iv-f-topic"><option value="">All topics</option>{topic_opts}</select></label>
          <label>Tier <select id="iv-f-tier"><option value="">All tiers</option>{tier_opts}</select></label>
          <label>My mark <select id="iv-f-mark"><option value="">Any</option><option value="none">Not marked yet</option><option value="got">Got it</option><option value="shaky">Shaky</option><option value="missed">Missed</option><option value="review">Shaky or missed</option></select></label>
          <span class="iv-shown" id="iv-shown" aria-live="polite"></span>
        </div>
        <div class="iv-row">
          <label>Mock interview <select id="iv-mock-n"><option value="5">5 questions</option><option value="10" selected>10 questions</option><option value="15">15 questions</option></select></label>
          <button type="button" class="iv-btn primary" id="iv-mock-start">Start a mock interview</button>
          <span class="iv-shown">Drawn at random from the questions the filters show, one at a time.</span>
        </div>
      </div>
      <div class="iv-mock" id="iv-mock" hidden aria-live="polite"></div>
    </section>

    <div class="iv-bank" id="iv-bank">"""]
    group = None
    section = None
    for it in items:
        if it["group"] != group:
            if group is not None:
                out.append("    </section>")
            group, section = it["group"], None
            out.append(f"""    <section class="step" id="{esc(it["group"])}">
      <div class="tag">{esc(it["group"])}</div>
      <h2>{esc(it["groupLabel"])}</h2>""")
        if it["sectionSlug"] != section:
            section = it["sectionSlug"]
            out.append(f'      <h3 id="{esc(it["group"])}.{esc(section)}">{esc(it["section"])}</h3>')
        out.append(_card(it))
    if group is not None:
        out.append("    </section>")
    out.append('      <p class="iv-empty" id="iv-empty" hidden>No question matches these filters.</p>')
    out.append("    </div>")
    body = "\n".join(out)
    page = site_pages.shell("Interview practice", body, cfg, v, active="interview", extra_css=CSS,
                            main_class="iv-main", article_class="iv-page")
    script = f'<script src="../assets/js/interview.js?v={esc(site_pages.js_version())}"></script>\n'
    return page + script + "</body>\n</html>\n"


# ---------------------------------------------------------------- build / check
def expected(cur: dict | None = None, root: Path = ROOT) -> dict[Path, str]:
    cur = cur or bi.load_curriculum()
    items = ib.load(cur, root / "harness" / "interview")
    return {root / "docs" / "interview" / "index.html": render(items, load_config(), version())}


def check(root: Path = ROOT) -> list[str]:
    """Bank problems (interview_bank.check) plus a stale or unexpected page, one per line."""
    problems = ib.check(bank=root / "harness" / "interview")
    return problems + site_pages.check_dir(expected(root=root), root / "docs" / "interview", root, REBUILD_CMD)


def build(quiet: bool = False, root: Path = ROOT) -> bool:
    return site_pages.build_dir(expected(root=root), root / "docs" / "interview", root, quiet)


def main(argv: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass
    if "--check" in argv:
        problems = check()
        for p in problems:
            print(f"{p} (run: python harness/interview_bank.py check, then {REBUILD_CMD})", file=sys.stderr)
        if problems:
            return 1
        print("docs/interview in sync")
        return 0
    print("docs/interview updated" if build() else "docs/interview already up to date")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
