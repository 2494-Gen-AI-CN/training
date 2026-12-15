---
kind: official
project: P2
title: Project 2: An AI-Assisted Business Workflow
status: published
handIn: projects/P2/
checkpoints:
- w11d4 Showcase
---

In a team of three or four, pick a business that is not the course's help centre and build one system for it with LangChain and LangGraph on Amazon Bedrock: a workflow that takes a request from intake to an outcome a person can check. It answers from the business's own documents, sends each request down the right route, uses tools, reviews its own draft, and stops for a person before anything consequential. The work runs from Wednesday 16 December 2026 to the showcase on Thursday 24 December 2026.

This is more than a chatbot. A request comes in, the system works out what kind of request it is, and different requests visibly end in different places: answered with sources, completed, rejected, or handed to a person.

## Goals and objectives

Goal: show an LLM application your team built that stays inside what it knows and what it is allowed to do, and that every member can explain step by step.

By the showcase your team can:

- Say who uses the system, what they ask of it and what it must never do.
- Draw the path one request takes through the graph, and name what each node adds.
- Show where the model's output is checked by code you wrote, not trusted as it comes.
- Show what the system does when it cannot answer, when a tool fails, and when an action needs a person.
- Make one change, measure it on the same test scenarios, and say whether it helped.
- Say what one run costs, and what you would not put in front of a real customer yet.

## The shape of the system

```text
Request
   |
Classify the request            (the model proposes a route, your code checks it)
   |
   +-- a question the documents answer   -> retrieve, answer with sources
   +-- a request that needs records      -> a worker with tools
   +-- anything else                     -> a fixed reply, or a person
   |
Draft
   |
Review the draft against the policy
   +-- approved                 -> completed
   +-- needs another try        -> back to the draft, up to a fixed limit
   +-- an action with a consequence -> pause for a person: approve or reject
   +-- cannot be resolved       -> sent to a person
```

Your graph does not have to match this drawing line for line. Every node and every route in it needs a reason a listener would accept.

## Choose a business

| Business | Roles it suggests | Tools it suggests | Routes it suggests |
| --- | --- | --- | --- |
| Vendor onboarding and risk review | intake and document check, onboarding planner, risk reviewer | vendor lookup, required-document checklist, create an approval request (simulated) | documents missing, standard onboarding, high-risk vendor, policy exception |
| Employee onboarding and access requests | onboarding planner, access coordinator, security reviewer | employee and role lookup, access matrix lookup, create a task (simulated) | standard employee, contractor, privileged access, manager approval missing |
| Purchase requests and their exceptions | request analyst, purchasing planner, policy reviewer | budget lookup, vendor lookup, submit for approval (simulated) | within policy, justification missing, new vendor, high-value purchase, rejected |
| Your own idea | three responsibilities you can tell apart | one that reads, one that acts (simulated) | three or more, one of which ends with a person |

An idea of your own is welcome when it has documents worth searching, a decision with more than one route, and an action that should not happen only because a model asked for it. Tell your trainer which business you chose before you start building.

## Team

- Teams of three or four, assigned by your trainer.
- One public repository per team in the course's GitHub organisation, named `p2-<team name>`. Every member has write access.
- Nobody commits to `main` directly. Work goes on a feature branch and arrives by pull request, and a teammate reads each pull request before it is merged.
- Every member has merged pull requests of their own, spread across the week. One way to split the work: one member owns the documents and retrieval, one the graph and its tools, one the page, the scenarios and the measurements. In a team of four, the page goes to one member and the scenarios and the measurements to another. Swap reviews across those lines so that each of you can explain every part.

| Team | Members |
|---|---|
| Team 1 | Hodo Abdirizak, David Lu, Astha Patel, Michael Skinner |
| Team 2 | Kiranjot Assi, Thanujann Dayaparan, Paul Ly, Gerardo Mora Govea |
| Team 3 | Sukhman Brar, Tristain Nguyen, Shashwat Sharma |
| Team 4 | Badr Al-Dhaibani, Achint Pal Singh, Pranav Patel |

## Data

- Invented by you or taken from a public source. No real person's name, email address, phone number or account detail anywhere in the repository.
- 20 or more documents that a customer or employee of the business would really ask about (policies, how-to articles, product sheets, frequently asked questions), each with an id and one or more other metadata fields such as a category or a date.
- The records your tools read (vendors, employees, budgets, orders) in a small CSV, JSON or SQLite file.
- Small enough to commit. The README says where the data came from, or that you wrote it.

## Requirements

- R-01 Ingest: a script loads your documents, splits them where the content needs it, embeds them with a Bedrock embedding model and stores them in a Chroma collection with their metadata. Running it twice does not duplicate anything.
- R-02 Retrieval: a retriever over the collection, with a reason for the number of results and the search type you chose. One metadata field is used for something: a filter, or a line shown with the answer.
- R-03 Grounded answer: a prompt template and a chain that answer only from the retrieved text. The answer is structured output with a schema of your own that carries the ids of the documents used. A cited id that was never retrieved is flagged, and a question the documents cannot answer gets "I do not know", not a guess.
- R-04 State: one typed state that every node reads and writes. Roles pass structured values through it, not loose text.
- R-05 Graph: four or more nodes, each with a job you can say in one sentence, from `START` to two or more named outcomes (for example completed, rejected, sent to a person).
- R-06 Branch: the request is classified and a conditional edge sends it down one of three or more routes. One route is the grounded answer of R-03.
- R-07 Roles: three with different responsibilities, for example one that triages, one that does the work with tools, one that reviews the draft. The same prompt under three names is one role.
- R-08 Tools: two or more. One only reads (look up a record, check a balance). One has a side effect, simulated by writing to a local file or table.
- R-09 Review loop: a reviewer checks each draft against the retrieved policy text and the record's facts. A rejected draft goes back for another try with the reviewer's feedback, and a counter in the state stops the loop after a fixed number of tries.
- R-10 Human approval: the side-effect tool never runs because the model asked for it. The graph pauses, shows a person what it is about to do, and continues or stops on their answer.
- R-11 Failure: one tool or model failure is handled. The request ends at a named outcome with a message a user can read, not a traceback.
- R-12 Memory: a follow-up message is understood from the conversation so far, kept per conversation by a LangGraph checkpointer.
- R-13 Interface: a Streamlit page where a user sends a request, reads the reply with its sources, sees the path the request took through the graph, and approves or rejects a paused action with a button.
- R-14 Record: every request writes one line to a log file: when, the message, the route, the documents retrieved, the outcome. Email addresses and phone numbers are masked before any model or log sees them.
- R-15 Scenarios: `scenarios.md` is written before the scenarios are run and holds, for each one, the input and the route and outcome you expect. Then each is run and what happened is recorded beside it.
- R-16 Improvement: one change, measured on the same scenarios before and after.

## Test scenarios

Six or more, and among them:

- One that is answered from the documents with no trouble.
- One that takes a visibly different route and uses a tool.
- One that pauses for a person, run twice: once approved, once rejected.
- One where a tool fails or the documents do not hold the answer.
- One where the reviewer rejects the first draft and the loop runs without passing its limit.
- One follow-up that only makes sense after the message before it.

## One improvement

Change one thing and run the same scenarios again: the chunk size, the number of results, the wording of a role's prompt, a field description in a schema, the reviewer's checklist, the retry limit, a guard in a routing function. Show before and after in one table, with a sentence on why it did or did not help.

## A suggested order

1. The business chosen, the documents written, the ingest script and the grounded answer running on your own data (R-01 to R-03).
2. The graph with its routes, tools and pause on your own business, run from a script (R-04 to R-10).
3. The page, the failure path, the log, the scenarios and the improvement (R-11 to R-16).
4. A full rehearsal from a fresh clone on the laptop that will present, before the showcase.

## Rules

- Python 3.12 in a virtual environment, with every package you import pinned in `requirements.txt`.
- Every model call goes to Amazon Bedrock in a member's own AWS account through a named profile. No access key, secret or account number is committed. The vector store, the logs and the virtual environment stay out of Git.
- Use a low-cost chat model and keep your budget alerts on. The README gives the model ids, the Region and what one full scenario run cost.
- The model proposes; your code decides. A route, a limit, a mask or an approval is a line of Python you can point to.
- A simulated action says it is simulated. The system never tells a user that an approval, a payment or a message happened in the real world.
- Starting from the code you typed during the course is fine. The business, the data, the prompts, the schemas, the tools and the scenarios are your team's own, and each of you can explain every line you kept.
- The work is your team's own. Talking a problem through with another team is fine; sharing code is not.

## Presentation

- When: Thursday 24 December 2026, in the afternoon, on the call.
- Length: 12 to 15 minutes per team, then questions.
- Every member speaks and runs or explains a part they built.
- Format: a live run from one laptop, with the README open for the diagram and the results. No slide deck is needed.
- Flow: the business and its user in two sentences; the graph's diagram and one request traced through it; the documents and how retrieval is set up; a live scenario that goes well; a live scenario that branches, fails or is rejected; the pause for a person, approved on the page; the improvement table; who built what; what you would not ship yet.
- Keep the saved output of one full scenario run in the repository, so a slow connection does not stop your demo.

## Hand-in

Before the showcase:

- In the team repository: the code, `requirements.txt`, the data, `scenarios.md` with expected and actual results, a sample of the log, and a README with the business and its user, the graph's diagram (its own Mermaid drawing is fine), how to run everything from a fresh clone including the profile to set, the results table, the improvement, the limitations, and a contributions section that says who built what.
- In each member's own learner repository: `projects/P2/README.md` with a link to the team repository, a paragraph on what you built, and links to your merged pull requests.

## What we look for

- It works from a fresh clone: following the README, the scenarios run and behave as your table says.
- It is one system: the answer from the documents, the tools, the review and the approval are parts of one graph, not separate programs.
- It knows its limits: the unanswerable question is refused, the failed tool ends somewhere sensible, the consequential action waits for a person, the loop ends.
- Each of you can explain it: every node, prompt and check has a reason, and you can say what the model decides and what your code decides.
- The team worked as a team: the pull requests show every member building and reviewing.
- The improvement is measured honestly, including when it did not help.
