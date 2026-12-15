# QC 5 study guide: RAG, LangChain, LangGraph and multi-agent systems

Covers the last day of week 9, all of week 10 and the first day of week 11. The QC round has two parts: a multiple-choice quiz and a spoken audit where you explain ideas out loud. The quiz mostly asks you to pick the right component for a scenario. In the audit, a short explanation with one example and one reason scores well.

How to use this guide:

1. Read one part at a time. Each part ends with the day pages to reread if a section feels thin.
2. Cover the "Say it out loud" lines and try to produce them yourself before reading them.
3. Learn the old names in Part 9. Questions often use the class names of older LangChain code, and the course built the current form of each one.
4. Do the self-test at the end without looking back, then check the answer key.

A good spoken answer gives the definition in one sentence, then an example, then the reason it matters or the trade-off.

**A note on names.** LangChain has renamed and replaced many classes. A question may say `LLMChain`, `ConversationBufferMemory` or `MultiQueryRetriever`. Each of those is an older, ready-made class for a job you built by hand with current parts. When you hear an old name, say what the class does, then say how current code does the same job. Part 9 has the full table.

## Part 1: RAG and Amazon Bedrock (week 9, day 5)

### 1.1 What RAG is and why it exists

A language model only knows what was in its training data. It has never seen your company's documents, and it knows nothing that happened after training ended. Asked about either, it may still write a confident answer that is wrong. That is called a **hallucination**.

**Retrieval-augmented generation (RAG)** fixes this at question time, in three moves:

1. **Retrieve**: search a knowledge base for the passages closest to the question.
2. **Augment**: put those passages in the prompt as context.
3. **Generate**: the model answers from the context.

The model is not retrained. Updating the knowledge base is enough to update the answers, which is why RAG is usually tried before fine-tuning: it is cheaper, quicker to change, and every answer can point to the passage it came from.

A RAG answer can go wrong in two ways, and it helps to name which one you are looking at:

- **Retrieval missed**: the right passage never reached the prompt.
- **The answer ignored the context**: the right passage was there and the model did not use it.

> **Say it out loud.** RAG retrieves relevant passages from a knowledge base and adds them to the prompt before the model answers. It is needed because a model does not know private or recent data and can make answers up. RAG grounds the answer in real documents without retraining the model.

### 1.2 The RAG pipeline in order

| Step | What happens | LangChain part |
|---|---|---|
| 1. Load | Files become `Document` objects (text plus metadata) | Document loader |
| 2. Split | Long text becomes chunks | Text splitter (a document transformer) |
| 3. Embed | Each chunk becomes a vector | Embedding model |
| 4. Store | Vectors and text are saved for search | Vector store |
| 5. Retrieve | The question is embedded and the nearest chunks come back | Retriever |
| 6. Generate | The model answers from the retrieved chunks | Chat model |

Steps 1 to 4 are **indexing** and run once, or whenever the documents change. Steps 5 and 6 run for every question.

Memory aid: **L**oad, **S**plit, **E**mbed, **S**tore, **R**etrieve, **G**enerate.

### 1.3 Amazon Bedrock

**Amazon Bedrock** is a fully managed AWS service that gives API access to foundation models from several providers (Amazon's Nova and Titan, Anthropic's Claude, Meta's Llama, Mistral and others). There are no servers to run and no models to host. You pay per token.

Why a company picks it:

- Nothing to host or patch.
- Access is controlled with IAM, the same permission system as the rest of AWS.
- Requests stay inside the company's AWS account and Region.
- One API reaches many models, so swapping models is a change of model id.

Calling it from Python with the AWS SDK:

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")
reply = client.converse(
    modelId=MODEL_ID,
    messages=[{"role": "user", "content": [{"text": "Hello"}]}],
)
```

Two facts to keep:

- The boto3 client that runs models is **`bedrock-runtime`**. The client named `bedrock` manages the account (listing models, for example) and cannot run a prompt.
- `bedrock-runtime` has two ways to call a model. **`converse`** uses one message format for every model. **`invoke_model`** is the older call, and its request body is different for each model provider. The course used `converse`.

### 1.4 Bedrock from LangChain

**LangChain** is an open-source framework for building applications on language models. It supplies the standard parts (models, prompts, loaders, splitters, vector stores, retrievers) and one interface for joining them.

The Bedrock classes live in the `langchain_aws` package:

| Class | What it is |
|---|---|
| `ChatBedrockConverse` | The current chat model class. It calls the Converse API. The course used this one. |
| `ChatBedrock` | The older chat model class in the same package. It calls `invoke_model`. Much existing code and many quiz questions name this one. |
| `BedrockEmbeddings` | The embedding model class (Titan Text Embeddings V2 in the course). |

If a question asks which LangChain class connects to chat models on Bedrock and the options offer `ChatBedrock`, that is the answer. In a spoken answer, name both and say `ChatBedrockConverse` is the newer one.

> **Say it out loud.** Bedrock is a managed AWS service that gives API access to foundation models with no servers to run, with IAM for access control. With the SDK I call the `bedrock-runtime` client, using `converse` or the older `invoke_model`. In LangChain I use a chat model class from `langchain_aws` with a model id: `ChatBedrockConverse`, or the older `ChatBedrock`.

**Reread:** [W9D5 LangChain, Bedrock and prompts](../docs/weeks/week-09/day-5-langchain-bedrock-and-prompts.html)

## Part 2: Prompt templates and output parsers (week 9, day 5)

### 2.1 Prompt templates

A **prompt template** is a prompt with named placeholders that are filled in when the code runs:

```python
from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([
    ("system", "Answer only from the context."),
    ("human", "Context:\n{context}\n\nQuestion: {question}"),
])
```

Why use one instead of building strings by hand:

- **Reusable**: one template serves every question.
- **Consistent**: every call gets the same instructions in the same place.
- **Checked**: a missing variable raises an error instead of sending a broken prompt.
- **Maintainable**: the wording lives in one place.

`PromptTemplate` builds a single string. `ChatPromptTemplate` builds a list of messages (system, human), which is what chat models take.

**Serialization** means saving a prompt to a file and loading it back, so prompts can be versioned and shared apart from the code. The course used LangChain's `dumps` and `loads`, which write JSON, inside its own `save_prompt` and `load_prompt` functions. Older code calls `prompt.save("prompt.json")` or `prompt.save("prompt.yaml")` and reads the file back with LangChain's own function of the same name, `load_prompt`. The quiz answer to "which formats" is JSON and YAML. Only load prompt files you wrote or trust, because loading rebuilds objects from the file's contents.

### 2.2 Output parsers

A model returns a message object holding text. An **output parser** turns that into the shape the program needs.

| Parser | Turns the reply into |
|---|---|
| `StrOutputParser` | A plain string |
| `CommaSeparatedListOutputParser` | A Python list |
| `JsonOutputParser` | A dict |
| `PydanticOutputParser` | A validated Pydantic object that matches a schema |

A parser that needs a particular format supplies **format instructions**, a piece of text you place in the prompt that tells the model how to lay out its reply.

Today the usual way to get a schema-shaped answer is `model.with_structured_output(Schema)`, covered in Part 5. `PydanticOutputParser` is the older way to do the same job: it asks for the schema in the prompt text and validates the reply.

> **Say it out loud.** A prompt template is a reusable prompt with placeholders filled at run time, which keeps prompts consistent and easy to maintain. An output parser converts the model's raw text into structured data such as a string, a list, JSON or a Pydantic object, so the rest of the program can rely on its shape.

**Reread:** [W9D5 LangChain, Bedrock and prompts](../docs/weeks/week-09/day-5-langchain-bedrock-and-prompts.html)

## Part 3: Data connections: loaders, splitters, embeddings, stores (week 10, day 1)

### 3.1 Document loaders

A **document loader** reads a source and returns a list of `Document` objects. Each `Document` has `page_content` (the text) and `metadata` (a dict: source file, row, category and so on). There are loaders for CSV, PDF, web pages, text files and many more. Keep the metadata you will want to filter on or cite later, such as an article id.

### 3.2 Splitting into chunks

Documents are split into chunks before embedding for three reasons:

1. **Token limits**: an embedding model and a chat model each accept a limited amount of text.
2. **Precision**: a small chunk is about one thing, so its vector matches a question about that thing. A whole document's vector is a blur of every topic in it.
3. **Cost and focus**: the prompt carries only the relevant passages, not whole files.

**Chunk overlap** repeats a little text at the end of one chunk at the start of the next, so a sentence cut at a boundary still appears whole in one of them.

`RecursiveCharacterTextSplitter` is the common choice. It tries to split on paragraphs first, then lines, then sentences, then words, so chunks break at natural places. Its two main settings are `chunk_size` and `chunk_overlap`.

Chunks too large retrieve vague matches and fill the prompt. Chunks too small lose the context that makes them make sense.

### 3.3 Embeddings and the vector store

An **embedding model** turns text into a vector, a list of numbers that captures meaning. Texts with similar meaning get vectors that are close together. The course used Titan Text Embeddings V2 (1,024 numbers per text). Documents and questions must be embedded with the same model, or the distances mean nothing.

A **vector store** saves the vectors with their text and metadata and runs similarity search. Chroma, FAISS and Pinecone are common ones. Chroma and FAISS run locally; Pinecone is a hosted service. The course used Chroma.

> **Say it out loud.** I split documents into chunks because models have token limits and smaller chunks give more precise search results. Overlap keeps a sentence at a boundary from being cut in half. `RecursiveCharacterTextSplitter` is the usual splitter because it breaks at paragraphs and sentences before it breaks mid-word.

**Reread:** [W10D1 document loaders and embeddings](../docs/weeks/week-10/day-1-document-loaders-and-embeddings.html)

## Part 4: Retrievers and chains (week 10, days 2 and 3)

### 4.1 Vector store versus retriever

| | Vector store | Retriever |
|---|---|---|
| What it is | A database of embeddings | An interface: question in, documents out |
| Job | Store vectors, run similarity search | Return the relevant documents for a query |
| Examples | Chroma, FAISS, Pinecone | `vectorstore.as_retriever()`, a multi-query retriever |

A retriever is usually built from a vector store with `vectorstore.as_retriever()`, and it can add logic on top of plain search:

- **k**: how many documents come back.
- **A metadata filter**: only documents in one category, for example.
- **MMR** (maximal marginal relevance): prefers results that are relevant and different from each other, so the top results are not five copies of the same passage.

A retriever does not have to sit on a vector store at all. Anything that takes a question and returns documents fits the interface.

### 4.2 Multi-query retrieval

A vague or oddly worded question can sit far from the article that answers it. A customer who types "i cant get in" wants the article titled "Resetting your password", and the two share no words.

**Multi-query retrieval** uses the model to rewrite the question several ways, searches with every version, and keeps each retrieved chunk once. It raises **recall**: more of the relevant documents are found. The price is one extra model call and several searches per question.

The ready-made class for this is **`MultiQueryRetriever`** (`MultiQueryRetriever.from_llm(retriever=..., llm=...)`). The course built the same thing by hand: a rewriter chain, then one batch of searches, then removing duplicates. If a question describes vague questions that miss relevant documents, the answer is `MultiQueryRetriever`.

### 4.3 Chains and the pipe

A **chain** is a fixed sequence of steps where the output of one step is the input of the next. In current LangChain you build one with the pipe:

```python
chain = prompt | model | StrOutputParser()
answer = chain.invoke({"question": "How long does a refund take?"})
```

This style is called **LCEL**, the LangChain Expression Language. Every part in a pipe is a **Runnable** and shares one interface: `invoke` (one input), `batch` (many inputs), `stream` (output piece by piece).

Two helpers appear in most RAG chains:

- A **dict of runnables** runs several steps on the same input and collects the results under named keys.
- **`RunnablePassthrough`** passes the input along unchanged. `RunnablePassthrough.assign(key=step)` adds one new key to a dict and keeps the rest.

### 4.4 The classic chains

Older LangChain shipped one class per chain shape. Questions still use these names, so learn what each did and what replaces it.

| Classic chain | What it does | Current form |
|---|---|---|
| `LLMChain` | One step: prompt, then model, then parser | `prompt \| model \| parser` |
| `SimpleSequentialChain` | Several steps in a row. Each step has **one input and one output**, and each output feeds the next step | `chain_one \| chain_two` |
| `SequentialChain` | Several steps in a row with **multiple named inputs and outputs** that later steps can pick from | A dict that grows with `RunnablePassthrough.assign` |
| `LLMRouterChain` | The model reads the input and **sends it to the most suitable chain** (maths questions to a maths chain, history questions to a history chain) | The model returns a label through structured output, and a function returns the chain for that label |
| `TransformChain` | Runs a **plain Python function** on the data, with no model call (cleaning, formatting, masking) | A function placed in the pipe |
| `LLMMathChain` | Turns a maths question into an expression and **computes it with Python** | The model calls a calculator tool |

How to tell them apart quickly:

- One input, one output per step: **Simple**SequentialChain.
- Named inputs and outputs: SequentialChain.
- "Send to the right chain": Router.
- "No LLM call, just a function": Transform.
- "Accurate arithmetic": Math.

`LLMMathChain` exists because a language model predicts text and is unreliable at arithmetic. The model's job is to write the expression; code computes the exact value.

> **Say it out loud.** `SimpleSequentialChain` runs steps in order with one input and one output each, so each output feeds the next step. `SequentialChain` allows several named inputs and outputs. `LLMRouterChain` uses the model to pick which chain handles an input. `TransformChain` runs a plain Python function without a model call. `LLMMathChain` has the model write an expression and Python compute it. In current LangChain these are written with the pipe, and the ideas are the same.

**Reread:** [W10D2 retrievers and first chains](../docs/weeks/week-10/day-2-retrievers-and-first-chains.html), [W10D3 chains and structured output](../docs/weeks/week-10/day-3-chains-and-structured-output.html)

## Part 5: Structured output and audit logging (week 10, day 3)

### 5.1 Structured output

Free text is hard for a program to use. The wording changes from call to call, so code that searches the text for a phrase breaks. **Structured output** makes the model fill a schema:

```python
from pydantic import BaseModel, Field

class CitedAnswer(BaseModel):
    answer: str = Field(description="The answer, from the context only")
    sources: list[str] = Field(description="Ids of the articles used")
    answered: bool = Field(description="False when the context does not answer")

structured_model = model.with_structured_output(CitedAnswer)
```

The result is an object with typed fields. The field descriptions act as instructions to the model. With `sources` as a field, the program can check each cited id against the ids that were retrieved and catch a citation the model invented.

### 5.2 Audit-trail logging

An **audit trail** is one record per request, written as it happens. A useful record holds:

- the time,
- the input (with contact details masked),
- the prompt or chain version and the model id,
- what was retrieved,
- the output and what it cited,
- who or which session asked.

Why keep it:

- **Debugging**: a wrong answer can be traced to its cause. If the right article is missing from `retrieved`, retrieval missed. If it is in `retrieved` and absent from `cited`, the answer ignored the context.
- **Compliance**: regulated businesses must show what a system said and why.
- **Accountability**: there is a record of every action the system took.

What never goes in the log: passwords, access keys, and unmasked personal details such as email addresses and phone numbers. JSON Lines (one JSON object per line) is a common format because each record is appended on its own line and is easy to read back.

> **Say it out loud.** Structured output makes the model return data that matches a schema, so the application gets predictable, machine-readable fields and does not break when the wording changes. Audit-trail logging records the input, prompt, model, output and time of each request, which is needed for debugging, for compliance, and for tracing a wrong answer back to its cause.

**Reread:** [W10D3 chains and structured output](../docs/weeks/week-10/day-3-chains-and-structured-output.html)

## Part 6: Conversation memory and Streamlit (week 10, day 4)

### 6.1 Why memory is needed

A model keeps nothing between calls. Every call stands alone. For a follow-up such as "and how long does that take?" to make sense, the earlier messages must be sent again with the new one. **Memory** is whatever stores those messages and decides which of them go into the next prompt.

### 6.2 The four classic memory types

| Classic class | What it keeps | Good for | Weakness |
|---|---|---|---|
| `ChatMessageHistory` | The raw list of messages, nothing more | The storage underneath the others | No policy: it only stores |
| `ConversationBufferMemory` | The **entire** conversation | Short chats | The prompt grows every turn until it hits cost and token limits |
| `ConversationBufferWindowMemory` | Only the **last k exchanges** | Long chats where recent turns matter most | Forgets everything older than the window |
| `ConversationSummaryMemory` | A **summary** of the conversation, written by the model | Very long chats where the whole context matters | An extra model call, and a summary loses detail |

Picking one from a scenario:

- "Keep everything": buffer.
- "Only the last k turns": buffer window.
- "Very long, over the token limit, and the whole conversation still matters": summary.
- "Long, costs are rising, recent turns are enough": buffer window.

### 6.3 How the course built the same three behaviours

These memory classes are legacy code. Current LangChain keeps conversation state in a **LangGraph** graph with a **checkpointer**, and the course built each behaviour that way:

| Behaviour | Classic class | Current form |
|---|---|---|
| Keep everything | `ConversationBufferMemory` | `MessagesState` saved by a checkpointer |
| Keep the last few | `ConversationBufferWindowMemory` | `trim_messages` applied when the messages are read |
| Summarise older turns | `ConversationSummaryMemory` | A summarise node that writes a `summary` key and removes old messages with `RemoveMessage` (or the built-in `SummarizationMiddleware`) |

Each conversation gets a **`thread_id`**. The checkpointer saves the state under that id, so two customers never see each other's messages and a conversation can be picked up later.

> **Say it out loud.** LangChain's classic memory types are `ChatMessageHistory` for the raw messages, `ConversationBufferMemory` for the whole conversation, `ConversationBufferWindowMemory` for the last k exchanges, and `ConversationSummaryMemory` for a model-written summary. For a very long conversation I would use the summary type, or the window type if recent turns are enough, because both keep the prompt small. Current code does the same with a LangGraph checkpointer, `trim_messages` and a summarise node.

### 6.4 Streamlit

**Streamlit** is a Python library for building web pages from a plain Python script, with no HTML, CSS or JavaScript. In LangChain projects it is the quick way to put a chat page in front of a chain or a graph.

| Piece | Job |
|---|---|
| `st.chat_input` | The box the user types in |
| `st.chat_message` | Draws one chat bubble (user or assistant) |
| `st.session_state` | Values that survive between reruns, such as the chat history or a thread id |
| `st.cache_resource` | Builds an expensive object (the graph, the model client) once and reuses it |

The fact that explains most Streamlit behaviour: **the whole script runs again from the top on every interaction**. Anything that must survive, such as the conversation so far, goes in `st.session_state`. Run a page with `streamlit run app.py`.

**Reread:** [W10D4 conversation memory and Streamlit](../docs/weeks/week-10/day-4-conversation-memory-and-streamlit.html)

## Part 7: Agentic AI and LangGraph (week 10, day 5)

### 7.1 LLM, chain, agent, agentic AI

| | Who decides the next step | Example |
|---|---|---|
| LLM | Nobody: one prompt, one answer | "Summarise this paragraph" |
| Chain | The programmer, in advance: a fixed sequence | Clean the message, retrieve, answer |
| Agent | The model: it chooses which tool to use and when to stop | Look up the order, then decide whether to check the refund policy |
| Agentic AI | A system working towards a goal on its own: it plans, uses tools, remembers, reviews its work and changes course | A support desk that routes, acts, reviews its draft and asks a person before a refund |

The one-line difference between a chain and an agent: **a chain follows fixed steps; an agent decides its actions and tools as it goes.**

The four core components of an agent:

1. **Autonomy**: it acts without step-by-step instructions.
2. **Planning**: it breaks a goal into steps.
3. **Memory**: short-term (this conversation) and long-term (across conversations).
4. **Tool use**: it calls APIs, databases and search to act on the world.

A model can only write text. It uses a tool by writing a **tool call**, a structured request naming the tool and its arguments. The program runs the tool and sends the result back to the model.

More autonomy means less predictability. A chain costs the same and takes the same path every time. An agent may take three steps or thirty.

### 7.2 Why chains fall short

A chain runs forward once. It cannot:

- **loop** (try again until a check passes),
- **branch** on a result (take a different path when confidence is low),
- **keep state** across many steps,
- **pause** for a person and continue later.

**LangGraph** models the workflow as a graph, which gives it cycles, conditional branching, persistent state and human checkpoints.

### 7.3 The building blocks of LangGraph

| Block | What it is |
|---|---|
| **State** | The shared data every node reads and updates, usually a `TypedDict` |
| **Node** | A function (or an agent) that takes the state and returns an update to it |
| **Edge** | A connection that says which node runs next |
| **Conditional edge** | An edge with a routing function that picks the next node from the current state |
| **Reducer** | A function attached to a state key that says how an update is merged into the existing value |
| `START`, `END` | The entry and exit points of the graph |

```python
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages

class State(TypedDict):
    messages: Annotated[list, add_messages]   # reducer: append
    route: str                                # no reducer: replace

builder = StateGraph(State)
builder.add_node("classify", classify)
builder.add_node("auto_reply", auto_reply)
builder.add_node("human_review", human_review)
builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", pick_route, ["auto_reply", "human_review"])
graph = builder.compile()
```

**Reducers** are the block people forget. Without a reducer, a node's update to a key **replaces** the old value. With one, the update is **merged**. `add_messages` appends new messages to the list instead of overwriting it. A reducer is also what lets two nodes that run in the same step both write to one key.

**Conditional edges** are how a graph branches. For "escalate to a person when confidence is low, otherwise reply": a classify node writes the confidence to the state, and a routing function on the conditional edge returns `"human_review"` or `"auto_reply"`.

### 7.4 Checkpointers, threads and memory

A **checkpointer** saves the state after every step, under a **`thread_id`**:

```python
from langgraph.checkpoint.memory import InMemorySaver

graph = builder.compile(checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "customer-42"}}
graph.invoke({"messages": [...]}, config)
```

What that buys:

- **Memory**: the next call with the same `thread_id` continues the conversation.
- **Resuming**: a run can stop and continue later, even after a failure.
- **History**: every saved step can be inspected.

`InMemorySaver` keeps checkpoints in memory and loses them when the program stops. Older code calls the same class `MemorySaver`. A real deployment uses a database-backed checkpointer (SQLite, Postgres).

### 7.5 Human in the loop

**Human in the loop (HITL)** pauses the graph at a chosen point so a person can approve, edit or reject an action before it happens. It is needed for actions that are costly to get wrong: payments, refunds, sending email, deleting data.

In LangGraph:

1. A node calls **`interrupt(...)`** with what the person needs to see. The graph stops and the checkpointer saves the state.
2. The person decides.
3. The graph is called again on the same thread with **`Command(resume=...)`** carrying the decision.

Two facts worth saying in an audit: an interrupt **needs a checkpointer**, because the paused state has to be stored somewhere; and on resume **the paused node runs again from its first line**, so nothing with a side effect should sit above the `interrupt` call.

### 7.6 Async and parallel tool calls

A model can ask for several tool calls in one step. When the tools are independent, they can run at the same time instead of one after another. Nodes can be `async` functions, a graph is run with `ainvoke`, and `asyncio.gather` runs several calls concurrently. Three one-second API calls then take about one second instead of three.

### 7.7 LangGraph agents versus classic LangChain agents

| | Classic agent (`AgentExecutor`, `initialize_agent`) | LangGraph |
|---|---|---|
| The loop | Built in and hidden | Written out as nodes and edges |
| Control | Little: a few settings | Full: custom loops, branches, caps |
| State | Kept inside the executor | Explicit, saved by a checkpointer |
| Human approval | Hard to add | `interrupt` |
| Several agents | Awkward | Designed for it |
| Debugging | Opaque | Each node's update can be streamed and read |

The classic classes are legacy. Current LangChain's `create_agent` builds the standard tool-calling loop as a LangGraph graph, so you get the prebuilt loop and the graph features together. Build a graph by hand when the flow needs its own branches, loops or pauses.

> **Say it out loud.** Chains are linear and fixed: they cannot loop, branch on a result or keep state across steps. LangGraph models the workflow as a graph. The state is shared data, nodes are functions that update it, edges connect nodes, conditional edges choose the next node from the state, and reducers say how updates are merged. A checkpointer saves the state under a thread id, which gives memory and lets a run pause with `interrupt` for human approval and resume later.

**Reread:** [W10D5 agentic AI and LangGraph fundamentals](../docs/weeks/week-10/day-5-agentic-ai-and-langgraph-fundamentals.html)

## Part 8: Multi-agent patterns, crewAI and security (week 11, day 1)

### 8.1 Planner, executor, critic

Three roles in one loop:

- The **planner** breaks the goal into steps.
- The **executor** carries out each step, using tools.
- The **critic** reviews the result and either approves it or sends it back for correction.

The loop of self-review catches errors before a person sees them. It needs a **cap** on the number of revisions, or a critic that is never satisfied loops forever.

### 8.2 Why split work across agents

One agent with twenty tools and a page of instructions gets confused: it picks the wrong tool and loses track of its instructions. Splitting gives each agent a narrow role, a focused prompt and a few tools. The gains:

- **Accuracy**: a focused agent makes fewer wrong choices.
- **Debugging**: a failure belongs to one agent.
- **Scale**: independent parts can run at the same time, and a part can be changed without touching the rest.

The cost is real: more model calls, more latency, and more places for a handoff to go wrong. Start with one agent and split when it stops coping.

### 8.3 The five patterns

| Pattern | Shape | Who picks the next step | Use it when |
|---|---|---|---|
| **Sequential (pipeline)** | A fixed line: research, write, edit | The code | The steps and their order are known |
| **Supervisor (router, hub and spoke)** | One central agent hands tasks to specialists and collects results | The supervisor, a model | Requests vary and need different specialists |
| **Hierarchical** | A supervisor whose workers are teams with their own supervisors | A model at each level | One supervisor would have too many workers |
| **Network (peer to peer)** | Any agent can hand to any other | Each agent | The path cannot be known in advance; hardest to control |
| **Parallel fan-out and fan-in** | A task is split across agents that run at the same time, then the results are merged | The code | The pieces are independent and speed matters |

Scenario cues:

- "A central agent assigns tasks and collects results": supervisor.
- "Five independent sources, as fast as possible": parallel fan-out and fan-in.
- "Research, then write, then edit": sequential pipeline.
- "Managers of managers": hierarchical.
- "Agents talk to each other directly": network.

In LangGraph, fan-out is done with `Send` from a conditional edge, and the fan-in key **needs a reducer** because several branches write to it in the same step. A handoff from one agent to another is a `Command` with `goto`. The **recursion limit** stops a graph that never ends.

A pipeline and a fan-out fix the path in code, so their cost is known before the run. A supervisor and a network let a model choose the path, so cost and behaviour vary.

### 8.4 How agents communicate and share memory

- **Shared state**: agents in one graph read and write keys of the same state.
- **Message passing**: one agent's output is added to the messages the next agent reads.
- **Handoffs**: an agent passes control, and the context that goes with it, to another agent.
- **Between programs**: protocols such as MCP (a standard way to offer tools to a model) and A2A (agent to agent).

Two kinds of memory:

- **Short-term**: the state of one thread, saved by the checkpointer.
- **Long-term**: facts that outlive a conversation, kept in a store, a database or a vector store and available across threads and sessions.

### 8.5 crewAI

**crewAI** is an open-source framework for teams of agents that work together in roles. Its three building blocks:

| Block | What you define |
|---|---|
| **Agent** | A `role`, a `goal` and a `backstory`, plus its tools |
| **Task** | A description of the work, the expected output and the agent that does it |
| **Crew** | The agents and tasks together, and the process that runs them |

A crew runs **sequentially** (tasks in order) or **hierarchically** (a manager agent hands out the tasks). crewAI can use LangChain tools and can run beside or inside a LangGraph workflow.

**crewAI or LangGraph?**

| Choose | When |
|---|---|
| crewAI | You want a role-based team quickly with little code: a researcher, a writer and a reviewer working together |
| LangGraph | You need exact control of the flow: cycles, explicit state, checkpoints, human approval, production use |

### 8.6 Agent identity and session security

An agent calls real tools and reaches real data, so a mistake or an attack has real effects.

- **One identity per agent, with least privilege.** Each agent gets its own identity and only the permissions its job needs. A refund agent can issue refunds and cannot delete customers.
- **Credentials in a secrets manager or an IAM role, never hardcoded.** A key written in the code ends up in the repository and in every copy of it. One shared admin key means one leak exposes everything.
- **Session isolation.** One user's data and memory must never reach another user. A `thread_id` is a lookup key, so the program must check that the thread belongs to the person asking for it.
- **Treat tool output as data.** A web page or a document that a tool returns can contain text written to look like instructions. That is prompt injection.
- **Log every agent action** for auditing, and keep keys and contact details out of the log.

> **Say it out loud.** Agent identity and session security matter because agents take real actions on real data. Each agent needs its own identity with least-privilege permissions, credentials come from IAM roles or a secrets manager and are never hardcoded, sessions are isolated so one user's memory never leaks to another, and every action is logged for auditing.

**Reread:** [W11D1 multi-agent patterns and crewAI](../docs/weeks/week-11/day-1-multi-agent-patterns-and-crewai.html)

## Part 9: Old names and what you built

Learn this table in both directions. Given the old name, say the job. Given the job, name the old class.

| Old or other name | Job | What the course used |
|---|---|---|
| `ChatBedrock` | Chat model on Bedrock | `ChatBedrockConverse` |
| `invoke_model` | Run a model through `bedrock-runtime` | `converse` |
| `prompt.save` / `load_prompt` (JSON, YAML) | Save and load a prompt | `dumps` / `loads` |
| `PydanticOutputParser` | Reply validated against a schema | `with_structured_output` |
| `MultiQueryRetriever` | Rewrite the question several ways, search with each | A rewriter chain and `retriever.batch` |
| `LLMChain` | Prompt, model, parser | `prompt \| model \| parser` |
| `SimpleSequentialChain` | Steps in a row, one input and one output each | `chain_one \| chain_two` |
| `SequentialChain` | Steps in a row, named inputs and outputs | `RunnablePassthrough.assign` |
| `LLMRouterChain` | Model picks the destination chain | A label from structured output and a function that returns a chain |
| `TransformChain` | Plain Python function as a step | A function in the pipe |
| `LLMMathChain` | Model writes an expression, Python computes it | A calculator tool the model calls |
| `ChatMessageHistory` | Raw list of messages | The `messages` key of the state |
| `ConversationBufferMemory` | Keep the whole conversation | `MessagesState` with a checkpointer |
| `ConversationBufferWindowMemory` | Keep the last k exchanges | `trim_messages` |
| `ConversationSummaryMemory` | Keep a model-written summary | A summarise node, or `SummarizationMiddleware` |
| `MemorySaver` | In-memory checkpointer | `InMemorySaver` |
| `AgentExecutor`, `initialize_agent` | The classic agent loop | `create_agent`, or a hand-built graph |
| FAISS | A local vector store | Chroma |

## Quick decision tables

**Scenario to component**

| If the scenario says... | Think... |
|---|---|
| The model does not know our private documents | RAG |
| Foundation models inside AWS, nothing to host | Amazon Bedrock |
| boto3 client that runs a model | `bedrock-runtime` |
| LangChain chat class for Bedrock | `ChatBedrock` / `ChatBedrockConverse` |
| Reusable prompt with placeholders | Prompt template |
| Raw model text into JSON or an object | Output parser |
| Text too long for the model, search results imprecise | Split into chunks |
| Sentences cut at chunk boundaries | Chunk overlap |
| Stores embeddings and searches them | Vector store |
| Returns relevant documents for a query | Retriever |
| Vague questions miss relevant documents | `MultiQueryRetriever` |
| Top results are near-duplicates | MMR |
| One input and one output per step | `SimpleSequentialChain` |
| Several named inputs and outputs | `SequentialChain` |
| Send each input to the best chain | `LLMRouterChain` |
| Python function, no model call | `TransformChain` |
| Accurate arithmetic | `LLMMathChain` |
| Keep the whole conversation | `ConversationBufferMemory` |
| Keep the last k exchanges | `ConversationBufferWindowMemory` |
| Very long conversation, whole context needed | `ConversationSummaryMemory` |
| Trace a wrong answer, prove what was said | Audit-trail logging |
| Quick chat page in Python | Streamlit |
| Fixed steps | Chain |
| The model picks tools and order | Agent |
| Loops, branches, state, pauses | LangGraph |
| Choose the next node from the state | Conditional edge |
| Append to a list instead of overwriting | Reducer |
| Save state, resume by `thread_id` | Checkpointer |
| A person must approve before the action | Human in the loop: `interrupt` and a checkpointer |
| Independent sources, as fast as possible | Parallel fan-out and fan-in |
| Central agent assigns and collects | Supervisor |
| Review and send back for correction | Critic |
| Agents, Tasks, Crew | crewAI |
| Hardcoded shared admin key | Wrong: least privilege and a secrets manager |

**LangGraph block to job**

| Block | Job |
|---|---|
| State | Shared data |
| Node | Does work, returns an update |
| Edge | Fixed "what runs next" |
| Conditional edge | Chosen "what runs next" |
| Reducer | How an update is merged |
| Checkpointer | Saves state per thread |
| `interrupt` | Pauses for a person |
| `Send` | Fans out to parallel branches |

## Self-test

Answer without looking back. The key follows.

### Multiple choice

1. A law firm's assistant keeps giving confident answers about the firm's own contracts that turn out to be invented. The fix that needs no retraining is:
   A. A larger model  B. RAG over the firm's contracts  C. A higher temperature  D. A longer system prompt

2. Which list is in the right order for building and using a RAG system?
   A. Split, load, store, embed, generate, retrieve  B. Load, embed, split, retrieve, store, generate  C. Load, split, embed, store, retrieve, generate  D. Embed, load, split, store, generate, retrieve

3. A bank wants Claude and Llama available through one API, inside its AWS account, with no model servers of its own. It should use:
   A. Amazon S3  B. Amazon EC2  C. AWS Lambda  D. Amazon Bedrock

4. A script must send a prompt to a Bedrock model with boto3. Which client does it create?
   A. `bedrock-runtime`  B. `bedrock-agent`  C. `sagemaker-runtime`  D. `s3`

5. A team has forty prompts written as f-strings scattered through the code, each worded a little differently. The LangChain feature that fixes this is:
   A. An output parser  B. A retriever  C. A prompt template  D. A checkpointer

6. Downstream code needs the model's reply as a validated object with `name` and `priority` fields. Which component does that?
   A. A text splitter  B. An output parser  C. A document loader  D. A vector store

7. A 300-page manual is embedded as one vector and search results are poor. The main fix is to:
   A. Split the manual into chunks before embedding  B. Use a larger `k`  C. Remove the metadata  D. Lower the temperature

8. What does chunk overlap protect against?
   A. Duplicate documents in the store  B. Context being cut off at chunk boundaries  C. Token costs  D. Slow embedding calls

9. Which statement is true?
   A. A retriever stores embeddings and a vector store writes answers  B. A vector store and a retriever are the same thing  C. A vector store holds and searches embeddings; a retriever returns relevant documents for a query  D. A retriever creates the embeddings

10. Customers type short, vague messages and the right article is often not retrieved. Which component is built for this?
    A. `TransformChain`  B. `ConversationBufferMemory`  C. `LLMMathChain`  D. `MultiQueryRetriever`

11. A chain has three steps. Each takes exactly one input and passes exactly one output to the next. Which classic chain is that?
    A. `SequentialChain`  B. `SimpleSequentialChain`  C. `LLMRouterChain`  D. `TransformChain`

12. A help desk bot must send billing questions to a billing chain and shipping questions to a shipping chain. Which classic chain decides?
    A. `LLMRouterChain`  B. `LLMMathChain`  C. `SimpleSequentialChain`  D. `TransformChain`

13. A step must strip email addresses from the text with a regular expression. No model call is needed. Which classic chain fits?
    A. `LLMChain`  B. `LLMRouterChain`  C. `LLMMathChain`  D. `TransformChain`

14. Why hand arithmetic to `LLMMathChain` instead of asking the model for the number?
    A. It is cheaper  B. It streams faster  C. The model writes an expression and Python computes the exact result  D. It stores the result in a vector store

15. A chatbot should remember only the three most recent exchanges. Which classic memory type?
    A. `ConversationSummaryMemory`  B. `ConversationBufferWindowMemory`  C. `ConversationBufferMemory`  D. `ChatMessageHistory`

16. Support conversations run to hundreds of turns and exceed the token limit, and early details still matter. Which classic memory type?
    A. `ConversationBufferMemory`  B. `ChatMessageHistory`  C. `ConversationSummaryMemory`  D. No memory

17. A regulator asks a company to show exactly what its assistant told a customer on a given day, and from which documents. What makes that possible?
    A. Audit-trail logging  B. A larger chunk size  C. Chunk overlap  D. MMR

18. In a Streamlit chat page, where does the conversation so far have to live so that it survives the next rerun?
    A. A local variable  B. `st.session_state`  C. `st.chat_input`  D. The prompt template

19. What separates an agent from a chain?
    A. An agent does not use a model  B. A chain cannot use a prompt  C. A chain follows fixed steps; an agent chooses its actions and tools as it goes  D. Nothing

20. A workflow must retry a draft until a check passes, up to three times. Why is a plain chain a poor fit?
    A. A chain cannot call a model  B. A chain cannot loop or branch on a result  C. A chain needs a GPU  D. A chain only works with Bedrock

21. In LangGraph, a function that reads the state and returns an update to it is:
    A. An edge  B. A reducer  C. A node  D. A checkpointer

22. Two nodes each add a message, and the second one wipes out the first. What is missing from the `messages` key?
    A. A conditional edge  B. A reducer  C. A thread id  D. An interrupt

23. After a classify node, the graph must go to `auto_reply` or to `human_review` depending on a confidence value in the state. Which feature?
    A. A conditional edge  B. A reducer  C. An output parser  D. A prompt template

24. An agent may issue refunds, and a manager must approve each one first. Which LangGraph capability?
    A. Parallel fan-out  B. `trim_messages`  C. A larger recursion limit  D. `interrupt` with a checkpointer

25. A user closes the chat and returns the next day, and the conversation continues where it stopped. What made that possible?
    A. An output parser  B. A document loader  C. A text splitter  D. A checkpointer and the same `thread_id`

26. A briefing needs figures from six unrelated systems and must be ready as fast as possible. Which pattern?
    A. Sequential pipeline  B. Parallel fan-out and fan-in  C. Network  D. A single agent loop

27. One agent receives every request, hands each to a specialist agent and gathers the results. Which pattern?
    A. Network  B. Sequential pipeline  C. Supervisor  D. Parallel fan-out and fan-in

28. In planner, executor, critic, the critic:
    A. Reviews the result and approves it or sends it back  B. Breaks the goal into steps  C. Calls the tools  D. Stores long-term memory

29. The three building blocks of crewAI are:
    A. Nodes, edges, reducers  B. Loaders, splitters, retrievers  C. Prompts, parsers, chains  D. Agents, tasks and a crew

30. Which setup is the secure one for a system of agents?
    A. One admin key in the source code, shared by every agent  B. One memory shared by all users  C. An identity per agent with least privilege, credentials from a secrets manager, sessions isolated  D. Logging turned off

### Explain out loud

Aim for 30 to 60 seconds each: definition, example, reason.

1. What is LangChain and why would a team use it?
2. What is RAG and what two problems of a bare model does it address?
3. Walk through a RAG pipeline from files to an answer, naming the LangChain part at each step.
4. What is Amazon Bedrock? Name two ways to call it from Python.
5. A company's data must stay in its AWS environment and it will not host models. What do you recommend and why?
6. What is a prompt template and what does it give you over a hardcoded string? What is prompt serialization?
7. What do output parsers do? Give two examples.
8. Why split documents into chunks, and what is overlap for?
9. Tell a vector store and a retriever apart.
10. Users ask vague questions and retrieval misses. What helps, how does it work, and what does it cost?
11. Compare `SimpleSequentialChain` and `SequentialChain`.
12. Say what `LLMRouterChain`, `TransformChain` and `LLMMathChain` each do, and how current LangChain writes the same thing.
13. Why do structured output and audit-trail logging make an application more reliable?
14. Name the four classic memory types and what each keeps.
15. Conversations are getting long and costly. Which memory approach do you choose, and what do you give up?
16. How is Streamlit used with LangChain, and why does `st.session_state` matter?
17. Tell an LLM, a chain, an agent and agentic AI apart.
18. Name the four core components of an agent, with an example of each.
19. Why do chains fall short for complex reasoning, and what does LangGraph add?
20. Name the building blocks of LangGraph and say what a reducer is for.
21. A bot should escalate to a person when its confidence is low. Describe the graph.
22. What is human in the loop, how does LangGraph do it, and when is it needed?
23. How does LangGraph remember a conversation, and what is a `thread_id`?
24. How do LangGraph agents differ from classic LangChain agents?
25. Describe the planner, executor, critic pattern. What stops the loop?
26. Name the five multi-agent patterns and give a use for two of them.
27. Why split a problem across several agents, and what does it cost?
28. How do agents communicate, and what is the difference between short-term and long-term memory?
29. What is crewAI, and when would you choose it over LangGraph?
30. Why do agent identity and session security matter? Name four practices.

### Answer key (multiple choice)

| # | Answer | Why |
|---|---|---|
| 1 | B | RAG grounds answers in the firm's documents at question time |
| 2 | C | Load, split, embed, store, then retrieve and generate |
| 3 | D | Managed access to foundation models inside AWS |
| 4 | A | `bedrock-runtime` runs models |
| 5 | C | One reusable prompt with placeholders |
| 6 | B | A parser turns raw text into a structured, validated object |
| 7 | A | Small chunks fit limits and match questions precisely |
| 8 | B | Overlap repeats boundary text in the next chunk |
| 9 | C | The store holds and searches; the retriever returns documents |
| 10 | D | It rewrites the question several ways and merges the results |
| 11 | B | One input and one output per step |
| 12 | A | The model routes each input to the best chain |
| 13 | D | A plain function with no model call |
| 14 | C | Code computes exactly; a model predicts text |
| 15 | B | The window type keeps the last k exchanges |
| 16 | C | A summary keeps the whole context in a small prompt |
| 17 | A | One record per request: input, retrieved, output, time |
| 18 | B | The script reruns from the top; session state survives |
| 19 | C | Fixed steps against choices made by the model |
| 20 | B | Chains run forward once |
| 21 | C | Nodes read the state and return updates |
| 22 | B | Without a reducer an update replaces the value |
| 23 | A | A routing function picks the next node from the state |
| 24 | D | `interrupt` pauses, the checkpointer holds the state |
| 25 | D | State saved per thread can be resumed |
| 26 | B | Independent work run at the same time, then merged |
| 27 | C | Hub and spoke: a central agent assigns and collects |
| 28 | A | The critic reviews and approves or returns |
| 29 | D | Agents, tasks and a crew |
| 30 | C | Least privilege, managed secrets, isolated sessions |
