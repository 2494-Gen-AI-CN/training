# D-0109 — The site gains an Interview practice page: one practice question per exit criterion of weeks 1 to 8, generated from harness/interview/

- Date: 2026-11-30
- Status: accepted
- Decision: The site gains an Interview practice page: one practice question per exit criterion of weeks 1 to 8, generated from harness/interview/
- Why: Interviews run Mon 2026-12-07 and Tue 2026-12-08 and cover weeks 1 to 8 only. Learners had the exit-criteria checklists and the per-step interview callouts but no one place to practise saying answers out loud across all eight weeks. The exit criteria of qc1 to qc4 are exactly those weeks (319 rows), so the bank is one question per row and stays in step with the checklists.
- Affects: harness/interview/week-01.json to week-08.json, harness/interview/AUTHORING.md, harness/interview_bank.py, harness/build_interview.py, docs/interview/index.html, docs/assets/js/interview.js, harness/metrics.json (interview bars), harness/site_pages.py SECTIONS, harness/build_index.py, harness/drift_check.py, harness/build_exit_pages.py, docs/index.html, docs/bump-css.sh, tests/test_interview.py, tests/helpers.py, AGENTS.md
- Supersedes: —
- Superseded-by: —

## Notes

Decided with the trainer in session. Source: every Required, Preferred and Stretch row of qc1 to qc4, one new question each, with the points a good answer covers and an optional follow-up. Every point is a fact the day's notes page or its research brief states; where the pages cover only part of a criterion the question is narrowed to that part and nothing is added from general knowledge. The questions are written fresh: the sample questions handed to QC (trainer repo, D-0103) stay private and the writers never opened them. Scope is implied by the files: a group is in the bank when one of its weeks has a file, so weeks 9 on are out until a week-09 file and the qc5 group exist. One generated page (filters, self-marks in localStorage under tc_interview, a mock-interview round); it reads without JavaScript. The page says plainly that these are not the questions an interviewer will ask. metrics.json interview: 2 to 5 points, 40 words a question, 35 a point, 30 a follow-up; the notes delivery and assumption phrases apply as whole words; stock words by word start, CamelCase code names exempt. Written by eight agents (one per week, opus at high effort) and reviewed by eight more against the pages. The calendar change for the two interview days is a separate decision, taken with the week-9 plan.
