# D-0115 — Project 2 is A Grounded Assistant or an Agent Workflow: a solo LangChain and LangGraph project on Bedrock with two options (RAG chatbot, agent workflow), no SageMaker, showcase on W11D4; drafted, not yet published

- Date: 2026-12-14
- Status: superseded
- Decision: Project 2 is A Grounded Assistant or an Agent Workflow: a solo LangChain and LangGraph project on Bedrock with two options (RAG chatbot, agent workflow), no SageMaker, showcase on W11D4; drafted, not yet published
- Why: The trainer asked for the spec on 2026-12-14 and ruled SageMaker out: at the pace of the room after the D-0114 re-slot, the three SageMaker days end the day before the showcase and nothing built on them could be finished. The two options are the ones weeks 9 to 11 build end to end in the room (D-0101): the RAG chatbot thread ends at week 10's 07-streamlit-chat, the agent option at week 11's 02-supervisor-and-fan-out, as the week-10 plan already tells the learners. Drawn from the reference cohorts' briefs (260629-AI-Engineer-Cognizant notes-and-demos project/project-2.md; AICogEngineer projects project-6) and narrowed: those ask one team of three for RAG, multi-agent LangGraph, tools, a loop and a UI in a single system; here a learner has about three working days beside full teaching days, so it is one option each, on a business and data of their own.
- Affects: projects/official/P2-assistant-or-agent-workflow.md, docs/projects/, STATUS.md
- Supersedes: —
- Superseded-by: D-0117

## Notes

Proposed by the session, for the trainer to confirm before the spec is published: solo (as P1, and the week-10 plan has each learner choose an option), 5 to 7 minutes each with a live run and no slide deck, test scenarios written before they are run, one measured improvement (carried over from P1). Kept from the reference brief: distinct roles, a read-only tool and a simulated side-effect tool, a capped loop, human approval before a consequential action, four scenario kinds, never claiming a simulated action was real. Dropped: SageMaker stretch, Snowflake and Pinecone, teams, a required UI for the agent option, retrieval inside the agent option. Status stays draft (no card, no calendar mark) until the trainer says publish; W11D4 is still planned, so a draft is valid.

Accepted 2026-12-14: the trainer chose in session to keep both options as drafted and to publish the spec now (D-0116 has the week it runs in); `status: published` the same day.
