# PathForge AI — Learning Path Generator

**Project 1 | LLM Application Engineer – Data Science Internship | Innomatics Research Labs**

An end-to-end Generative AI application that transforms any target skill or domain (broad, narrow, or advanced) into a structured, logical, stage-wise learning roadmap—complete with **LangChain LCEL orchestration**, **parallel analysis**, **conditional routing**, **Gradio 5 Studio UI**, **Langfuse observability**, **automated evaluation**, **Redis caching**, and **input/output guardrails**.

---

## Problem Statement

Learners often know the skill they want to learn, but do not know how to break it into manageable stages. Without structure, they jump between resources and topics inefficiently, which slows progress.

The objective of this project is to build a Generative AI system that accepts a target skill or domain as input and generates a general, logical, stage-wise learning roadmap grounded strictly in the provided input.

### Expected Output Schema

```json
{
  "learning_stages": ["string"],
  "key_topics": ["string"],
  "learning_goal_summary": "string"
}
```

---

## Project Objectives

1. Convert unstructured skill goals into ordered, logical learning stages and key topics.
2. Adapt roadmap depth dynamically based on whether the skill is **broad** (*Data Science*), **narrow** (*Pandas*), or **advanced** (*Quantum Error Correction*, *RLHF*).
3. Prevent hallucinated roadmaps, prompt injections, spam, unsafe requests, and schema violations using strict **input & output guardrails**.
4. Optimize latency and LLM cost with **Redis caching** (with transparent in-memory TTL fallback).
5. Monitor execution traces, latency, token estimates, and guardrail events via **Langfuse observability**.
6. Validate quality systematically through an **18-case synthetic evaluation suite**.
7. Deliver a modern, interactive **Gradio 5 Studio UI** with visual stage timelines, exact JSON export, Markdown export, live evaluation dashboard, cache benchmarks, and guardrails sandbox.

---

## Workflow & Architecture

```mermaid
flowchart TD
    A[User Input: Target Skill] --> B[Input Guardrails]
    B -->|Blocked| X[Guardrail Rejection + Trace]
    B -->|Pass| C{Redis Cache Lookup}
    C -->|HIT| D[Return Cached Roadmap]
    C -->|MISS| E[RunnableParallel Analysis]
    E --> E1[Scope Chain - Pydantic]
    E --> E2[Domain Chain - Pydantic]
    E --> E3[Safety Chain - Pydantic]
    E --> E4[Prerequisites Chain - CSV Parser]
    E1 & E2 & E3 & E4 --> F{RunnableBranch Router}
    F -->|Invalid / Ambiguous| G1[Clarification Chain]
    F -->|Advanced| G2[Advanced Roadmap Chain]
    F -->|Narrow| G3[Narrow Roadmap Chain]
    F -->|Broad| G4[Broad Roadmap Chain]
    G1 & G2 & G3 & G4 --> H[Output Guardrails]
    H --> I[Step 9: Learning Plan Ticket]
    I --> J[Langfuse Trace + Redis Store]
    J --> K[Gradio Studio UI + Exact JSON]
```

See detailed step-by-step docs:
- [docs/01_problem_understanding.md](docs/01_problem_understanding.md) — Step 1 analysis
- [docs/02_workflow_documentation.md](docs/02_workflow_documentation.md) — All 11 implementation steps + production components
- [docs/03_submission_kit.md](docs/03_submission_kit.md) — LinkedIn post draft, video script & submission checklist

---

## Technologies & Tools Used

| Layer | Technology |
| :--- | :--- |
| LLM Provider | **Google Gemini** (`gemini-2.5-flash`) via `init_chat_model()` |
| Orchestration | **LangChain LCEL** (`RunnableParallel`, `RunnablePassthrough`, `RunnableBranch`, `ChatPromptTemplate`) |
| Output Parsing | `PydanticOutputParser`, `CommaSeparatedListOutputParser`, `StrOutputParser` |
| Graph Visualization | **Grandalf** ASCII graph + Mermaid |
| Deployment UI | **Gradio 5** (custom SaaS Studio CSS, 5 interactive tabs) |
| Observability | **Langfuse** SDK + local structured trace buffer |
| Caching | **Redis 7** (SHA-256 keys, TTL, hit/miss stats) + in-memory TTL fallback |
| Guardrails | Custom rule + Pydantic v2 input/output validation engine |
| Evaluation & Testing | Automated 18-case synthetic evaluation suite + `unittest` / `pytest` |

---

## Folder Structure

```text
learning-path-generator/
├── app.py                              # Gradio 5 Studio Web Application (5 tabs)
├── requirements.txt                    # Project dependencies
├── .env.example                        # Safe environment variable template
├── .gitignore                          # Excludes .env, secrets, caches, venv
├── docker-compose.yml                  # Optional one-command Redis 7 container
├── config/
│   └── settings.py                     # Typed env configuration loader
├── src/
│   ├── schemas.py                      # Exact required schema + analysis & ticket schemas
│   ├── llm_config.py                   # Gemini initialization via init_chat_model()
│   ├── prompts.py                      # ChatPromptTemplates & Output Parsers
│   ├── guardrails.py                   # Input & Output Guardrails
│   ├── cache.py                        # Redis Caching + In-Memory TTL fallback
│   ├── observability.py                # Langfuse tracing + local trace ring buffer
│   ├── fallback_engine.py              # Honest local demo mode (when no API key)
│   ├── workflow.py                     # RunnableParallel, RunnableBranch & E2E pipeline
│   ├── graph_viz.py                    # Grandalf ASCII & Mermaid workflow renderers
│   ├── ui_components.py                # Styled HTML/CSS Studio cards & timeline UI
│   └── chains/
│       ├── analysis_chains.py          # 4 parallel analysis chains
│       ├── generator_chains.py         # 4 specialized generation chains
│       └── plan_builder.py             # Step 9 structured Learning Plan Ticket builder
├── data/
│   └── synthetic_test_cases.json       # Clearly labeled synthetic evaluation dataset (18 cases)
├── evaluation/
│   ├── metrics.py                      # Schema, route, guardrail, stage & grounding checks
│   ├── evaluate.py                     # Evaluation runner (CLI + Gradio)
│   └── reports/                        # Generated latest_report.json & latest_report.md
├── tests/
│   └── test_pipeline.py                # Automated unit & integration tests
├── notebooks/
│   └── Learning_Path_Generator_Workflow.ipynb  # 11-step notebook mirroring reference workflow
└── docs/
    ├── 01_problem_understanding.md
    ├── 02_workflow_documentation.md
    └── 03_submission_kit.md
```

---

## Installation & Execution

### 1. Clone & Create Virtual Environment

```bash
git clone <your-github-repo-url>
cd learning-path-generator
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment Variables (Optional for Demo, Required for Live Gemini)

```bash
cp .env.example .env
```

Edit `.env` locally (never commit `.env`!):
- `GOOGLE_API_KEY`: Your Google Gemini API key from Google AI Studio
- `REDIS_URL`: Default `redis://localhost:6379/0`
- `LANGFUSE_PUBLIC_KEY` / `LANGFUSE_SECRET_KEY` / `LANGFUSE_HOST`: From Langfuse Cloud or self-hosted instance

> **Honest Fallback Mode:** If `GOOGLE_API_KEY` is missing or LangChain isn't installed yet, the app transparently runs in `DEMO_FALLBACK` mode and clearly displays a mode badge in the UI and telemetry—never faking a live LLM call.

### 3. (Optional) Start Redis Locally

```bash
docker compose up -d
```

### 4. Launch the Gradio Studio UI

```bash
python app.py
```

Open **http://127.0.0.1:7860** in your browser.

### 5. Run Evaluation Suite & Automated Tests

```bash
# Run full 18-case synthetic evaluation suite & generate reports
python -m evaluation.evaluate

# Run unit & integration tests
python -m unittest discover -s tests -v
```

---

## Key Features Implemented

- **Roadmap Studio UI**: Modern SaaS-inspired Gradio 5 interface with visual stage timeline cards, topic chips, prerequisite pills, exact JSON viewer, step-9 Learning Plan Ticket, session history, and one-click JSON/Markdown downloads.
- **Dynamic Multi-Chain Routing**: Automatically distinguishes broad domains (*Data Science* → 4 stages), narrow tools (*Pandas* → 3 focused stages), advanced topics (*Quantum Error Correction* → 4 rigorous stages), and vague queries (*help me* → clarification prompt).
- **Defense-in-Depth Guardrails**: Blocks prompt injections (English + Hinglish), unsafe/harmful queries, promotional spam/URLs, gibberish, and empty/oversized inputs; redacts PII; strictly validates output Pydantic schema and blocks secret/refusal leaks.
- **Redis Caching + Benchmark Tool**: Deterministic SHA-256 cache keys with configurable TTL, hit/miss/rate counters, key browser, flush button, and built-in **HIT vs MISS speedup benchmark**.
- **Langfuse Observability**: Full span-level trace export to Langfuse plus live local trace table showing trace ID, execution mode, route, cache outcome, guardrail status, latency, and estimated tokens.
- **Automated Evaluation Dashboard**: Run all 18 synthetic test cases directly inside the Gradio UI or via CLI and download the JSON report.

---

## Security Notice

- Never upload `.env`, API keys, passwords, tokens, or private datasets to GitHub.
- All test inputs in `data/synthetic_test_cases.json` are **synthetically generated** for testing and evaluation.

---

## Demo & Submission Links

- **GitHub Repository:** *(add your link after upload)*
- **Live Demo / Video Presentation:** *(add your link)*
- **LinkedIn Post:** *(add your link)*
