---
kind: official
project: P2
title: Project 2: A Grounded Assistant or an Agent Workflow
status: published
handIn: projects/P2/
checkpoints:
- w11d4 Showcase
---

Working on your own, pick a business that is not the course's help centre and build one of two things for it with LangChain and LangGraph on Amazon Bedrock: a chatbot that answers from the business's own documents and shows where each answer came from, or an agent workflow that takes a request from intake to an outcome a person can check. The work runs to the showcase on Thursday 24 December 2026.

## Goals and objectives

Goal: show an LLM application that you built, that stays inside what it knows and what it is allowed to do, and that you can explain step by step.

By the showcase you can:

- Say who uses the application, what they ask of it and what it must never do.
- Draw the path one request takes through your code, and name what each step adds.
- Show where the model's output is checked by code you wrote, not trusted as it comes.
- Show what the application does when it cannot answer or should not act.
- Make one change, measure it on the same test scenarios, and say whether it helped.
- Say what one run costs, and what you would not put in front of a real customer yet.

## Choose one

| Option | What you build | What to report |
| --- | --- | --- |
| A. Grounded chatbot (retrieval-augmented generation) | A chat page that answers questions from your own document collection, cites the documents it used, and remembers the conversation | For each test question: the documents retrieved, the documents cited, and whether the answer was right, refused or wrong. |
| B. Agent workflow | A LangGraph graph that classifies a request, sends it down the right route, uses tools, checks its own draft, and stops for a person before anything consequential | For each test request: the route you expected, the route the graph took, the tools called, and the outcome. |

Businesses that suit either option: vendor onboarding and risk review, employee onboarding and access requests, purchase requests and their exceptions, an IT service desk, a clinic's bookings and policies, a university's course catalogue and regulations, a landlord's maintenance requests. Your own idea is welcome if it has documents worth searching (option A) or a decision with more than one route (option B).

## Data

- Invented by you or taken from a public source. No real person's name, email address, phone number or account detail anywhere in the repository.
- Option A: 20 or more documents or records that a customer or employee would really ask about (policies, how-to articles, product sheets, frequently asked questions), each with an id and one or more other metadata fields such as a category or a date.
- Option B: the records your tools read (orders, vendors, employees, budgets) in a small CSV, JSON or SQLite file, and one short policy text the reviewing step checks a draft against.
- Small enough to commit. The README says where the data came from, or that you wrote it.

## Build: option A, the grounded chatbot

- Ingest: a script that loads your documents, splits them where the content needs it, embeds them with a Bedrock embedding model and stores them in a Chroma collection with their metadata. Running it twice does not duplicate anything.
- Retrieval: a retriever over the collection, with a reason for the number of results and the search type you chose. One metadata field is used for something: a filter, or a line shown with the answer.
- Answer: a prompt template and a chain that answers only from the retrieved text. The answer is structured output with a schema of your own: the answer text, the ids of the documents used, and whether the documents held the answer.
- Checks in your code: a cited id that was never retrieved is flagged, and a question the documents cannot answer gets "I do not know", not a guess.
- Routing: a message that is not about the business gets a fixed reply and no search.
- Privacy and record: email addresses and phone numbers are masked before any model or log sees them, and every answer writes one line to a log file: when, the masked message, the ids retrieved, the ids cited, answered or not.
- Memory: a follow-up question ("and for part-time staff?") is understood from the conversation so far, kept per conversation by a LangGraph checkpointer.
- Interface: a Streamlit chat page that shows each answer with its sources and can start a new conversation.

## Build: option B, the agent workflow

- State: one typed state that every node reads and writes. Roles pass structured values through it, not loose text.
- Graph: four or more nodes, each with a job you can say in one sentence, from `START` to one or more named outcomes (completed, rejected, sent to a person).
- Branch: one or more conditional edges, so two different requests visibly take two different routes.
- Roles: two or more with different responsibilities, for example one that plans or triages, one that does the work with tools, one that reviews the draft against the policy. The same prompt under three names is one role.
- Tools: two or more. One only reads (look up a record, check a balance, read a policy). One has a side effect, simulated by writing to a local file or table.
- Loop: one route sends a rejected draft back for another try, with the reviewer's feedback, and a counter in the state stops it after a fixed number of tries.
- Human approval: the side-effect tool never runs because the model asked for it. The graph pauses, shows a person what it is about to do, and continues or stops on their answer.
- Trace: a run prints or shows its path node by node, so a listener can follow one request through the graph.
- Interface: the terminal is enough. A Streamlit page is optional.

## Test scenarios

Write `scenarios.md` before you run them: the input, and what you expect to happen. Then run each one and record what did happen.

- Option A, eight or more questions: four the documents answer, two they do not, one off-topic message, and one follow-up that only makes sense after the question before it. One of the eight carries an email address or a phone number.
- Option B, four or more requests: one that completes with no trouble, one that takes a different route, one that stops for a person, and one where the reviewer rejects the first draft and the loop runs without passing its limit.

## One improvement

Change one thing and run the same scenarios again. Option A: the chunk size, the number of results, the search type, the wording of a prompt, a field description in the schema. Option B: a role's prompt, the reviewer's schema, the retry limit, a guard in a routing function. Show before and after in one table, with a sentence on why it did or did not help.

## Rules

- Python 3.12 in a virtual environment, with every package you import pinned in `requirements.txt`.
- Every model call goes to Amazon Bedrock in your own AWS account through a named profile. No access key, secret or account number is committed. The vector store, the logs and the virtual environment stay out of Git.
- Use a low-cost chat model and keep your budget alert on. The README gives the model ids, the Region and what one scenario run cost you.
- The model proposes; your code decides. A route, a limit, a mask or an approval is a line of Python you can point to.
- A simulated action says it is simulated. The application never tells a user that a refund, an approval or a message happened in the real world.
- Starting from the code you typed during the course is fine. The business, the data, the prompts, the schemas and the scenarios are your own, and you can explain every line you kept.
- The work is your own. Talking a problem through with someone is fine; sharing code is not.

## Presentation

- When: Thursday 24 December 2026, on the call.
- Length: 5 to 7 minutes each, questions included.
- Format: a live run from your own laptop, with the README open for the diagram and the results. No slide deck is needed.
- Flow: the business and its user in two sentences, the diagram of one request's path, a live scenario that goes well, a live scenario where the application refuses, pauses or loops, the improvement table, what you would not ship yet.
- Keep the saved output of one full scenario run in the repository, so a slow connection does not stop your demo.

## Hand-in

Push to `projects/P2/` in your learner repository before the showcase: the code, `requirements.txt`, the data, `scenarios.md` with expected and actual results, a sample of the log (option A) or of a run's trace (option B), and a README with the business and its user, a diagram of the path a request takes (the graph's own Mermaid drawing is fine for option B), how to run everything from a fresh clone including the profile to set, the results table, the improvement, and the limitations.

## What we look for

- It works from a fresh clone: following the README, the scenarios run and behave as your table says.
- It knows its limits: the unanswerable question is refused, the consequential action waits for a person, the loop ends.
- You can explain it: every step, prompt and check has a reason, and you can say what the model decides and what your code decides.
- The improvement is measured honestly, including when it did not help.
