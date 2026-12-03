# D-0111 — Demo thread p2-rag-chatbot (weeks 9 and 10, demo-repo rag-chatbot/) is registered; weeks 9 and 10 call Bedrock through a named AWS profile

- Date: 2026-12-03
- Status: accepted
- Decision: Demo thread p2-rag-chatbot (weeks 9 and 10, demo-repo rag-chatbot/) is registered; weeks 9 and 10 call Bedrock through a named AWS profile
- Why: config.json threads requires a P2 thread by decision entry before its first week is planned, and the week-plan author may not invent one. D-0108 made week 9 one RAG chatbot thread and D-0110 runs it from W9D3 to W10D2, so the thread's range is weeks 9 and 10. llm.byWeek.9 still named AWS_BEARER_TOKEN_BEDROCK from before D-0108, which chose credentials in a profile; week 10 had no entry and would have fallen back to the Anthropic default, which learners may not use.
- Affects: harness/config.json (threads.p2-rag-chatbot; llm.byWeek.9 envKey AWS_PROFILE and auth; llm.byWeek.10 added, same as week 9), harness/plans/week-09.md and week-10.md (to write), demo-repo rag-chatbot/ on prep/week-09 and prep/week-10
- Supersedes: —
- Superseded-by: —

## Notes

The thread starts cold at W9D3 (no earlier block). Week 10's own agentic blocks (W10D3 to W10D5) are outside this thread; whether they extend it or get a thread of their own is settled before the week-10 plan, by another entry if a thread is added. A Bedrock API key (bearer token) would be a lighter setup on a personal account than an IAM user with the AWS CLI; D-0108's profile choice stands unless the trainer supersedes it.
