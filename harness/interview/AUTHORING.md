# Writing the interview bank (D-0109)

Brief for whoever writes or reviews `harness/interview/week-NN.json`. The file format and the checks are in
`harness/interview_bank.py` (docstring); the bars are `harness/metrics.json` `interview`.

## What an entry is

One entry per exit criterion the week teaches (`python harness/interview_bank.py todo <week>` lists them with the
day page and the notes step that teaches each). Entries go in the order `todo` prints them.

    {"id": "<criterion id>", "q": "...", "points": ["...", "..."], "followUp": "..."}

- `q`: the question as an interviewer says it to a junior candidate. One question, at most 40 words.
- `points`: what a good answer covers. 2 to 5 points, at most 35 words each. Each point states the fact itself
  ("A primary key is unique and never NULL"), never a pointer to it ("mentions primary keys").
- `followUp`: optional, at most 30 words. The probe an interviewer would add next. Use it on about a third of
  the entries, where there is a natural one.

## Rules

1. The question tests its criterion and nothing wider. Read the criterion text first.
2. Every point is a fact the day's notes page states (the linked page under `docs/weeks/`, mainly the step
   `todo` names, its Takeaways, its "Say it in an interview" callout and Check yourself). The week's research
   briefs (`harness/research/week-NN/*.md`, `## Notes depth`, the "Interview questions" bullets end with
   criterion ids) are the second source. Nothing from general knowledge. Where the page is thin on a Stretch
   row, keep the answer to what the page says and use fewer points.
3. Vary the form across the file: explain, compare two things, "when would you", "what happens if", "walk me
   through", a short scenario. Do not restate the criterion with "Explain" in front of every row.
4. Each question stands alone: no "as in step 3", no reference to another question, a page or a week.
5. Audience: recent CS graduates at their first technical interview. Assume nothing from outside the course and
   never write that the reader already knows something.
6. Use the names and APIs the notes pages teach (for example Keras, not TFLearn). Nothing that the course
   teaches only from week 9 on, unless the criterion itself names it.
7. Plain text only: no markdown, no backticks, no HTML, no line breaks. Code names are written bare (git rebase,
   GROUP BY, model.fit).
8. Wording: no em dashes; no "not X but Y" or "it is not just X" contrasts; no one-line slogan closers; none of
   the stock words in `metrics.json` `interview.stockWords`; nothing about a classroom, a trainer or a demo.
   Follow the spelling of the notes pages.
9. Never open `trainer/` or `demo-repo/`. Change no file but the week's JSON file. No git commands.

## Check

    python harness/interview_bank.py check

Lines that name your week's file are yours to fix; lines about other weeks are not.
