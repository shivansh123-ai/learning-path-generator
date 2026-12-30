# Complete 11-Step Workflow & Production Layer Documentation

This document maps every guideline from **Project 1 Implementation & Completion Guidelines** directly to the files and components in this repository.

## Part A — 11-Step Core Implementation Workflow

| Step | Requirement | Implementation File(s) | Key Purpose |
| :--- | :--- | :--- | :--- |
| **Step 1** | Problem Understanding | `docs/01_problem_understanding.md` | Defines problem, users, value, AI role & exact output schema |
| **Step 2** | Install Required Libraries | `requirements.txt` | `langchain`, `langchain-core`, `langchain-google-genai`, `grandalf`, `pydantic`, `gradio`, `langfuse`, `redis`, `python-dotenv`, `pytest` |
| **Step 3** | Configure the LLM | `src/llm_config.py` | Initializes Google Gemini via `init_chat_model()` with `.env` loading & honest fallback status |
| **Step 4** | Prompts & Output Parsers | `src/prompts.py`, `src/schemas.py` | `ChatPromptTemplate` (System + Human) + `PydanticOutputParser`, `CommaSeparatedListOutputParser`, `StrOutputParser` |
| **Step 5** | Individual Analysis Chains | `src/chains/analysis_chains.py` | 4 LCEL chains: `scope_chain`, `domain_chain`, `safety_chain`, `prerequisites_chain` |
| **Step 6** | Parallel Analysis Execution | `src/workflow.py` | `RunnableParallel` + `RunnablePassthrough` execute all 4 analysis tasks together while retaining original input |
| **Step 7** | Generation Chains | `src/chains/generator_chains.py` | 4 specialized chains: `broad_roadmap_chain`, `narrow_roadmap_chain`, `advanced_roadmap_chain`, `clarification_chain` |
| **Step 8** | Conditional Routing | `src/workflow.py` | `RunnableBranch` routes invalid/ambiguous → clarification, advanced → deep roadmap, narrow → focused sprint, broad → full track |
| **Step 9** | Structured Action Ticket | `src/chains/plan_builder.py` | Creates `LearningPlanTicket` (priority depth, assigned track, milestones, pace, human review flag) — analog to ReviewPulse Support Ticket |
| **Step 10** | Integrate Complete App | `src/workflow.py` | Single callable `run_learning_path_pipeline()` executing guardrails → cache → parallel analysis → routing → ticket → output guardrail → trace → cache store |
| **Step 11** | Multi-Scenario Testing | `data/synthetic_test_cases.json`, `evaluation/evaluate.py`, `tests/test_pipeline.py` | 18 synthetic scenarios covering broad, narrow, advanced, Hinglish, vague, spam, prompt injection, unsafe & gibberish |

## Part B — Production Completion Components

### 3.1 Deployment using Gradio (`app.py`, `src/ui_components.py`)
- Built with **Gradio 5** and a custom responsive CSS design system (`Inter` + `JetBrains Mono`).
- **5 interactive tabs**:
  1. *Roadmap Studio* — Visual timeline, exact JSON schema, parallel analysis view, Learning Plan Ticket, export buttons, session history.
  2. *Pipeline & Architecture* — 11-step card overview, Grandalf ASCII / blueprint DAG, Mermaid source.
  3. *Evaluation Dashboard* — One-click runner for all 18 synthetic test cases with KPI cards and downloadable JSON report.
  4. *Cache & Observability* — Redis backend status, hit/miss metrics, key browser, flush, HIT vs MISS speedup benchmark, Langfuse trace table.
  5. *Guardrails Lab* — Direct sandbox for testing Input and Output guardrails independently.

### 3.2 Observability using Langfuse (`src/observability.py`)
- Connects to real **Langfuse** when `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` are configured.
- Captures spans (`input_guardrail`, `cache_lookup`, `parallel_analysis`, `conditional_routing`, `output_guardrail`, `plan_ticket_builder`), latencies, route decisions, guardrail status, and estimated token usage.
- Maintains a thread-safe local ring buffer so traces remain inspectable in the UI even offline.

### 3.3 Evaluation (`evaluation/metrics.py`, `evaluation/evaluate.py`)
Measures:
- **Overall Pass Rate**
- **Guardrail Accuracy** (blocking unsafe/spam/injection/gibberish, passing legitimate skills)
- **Routing Accuracy** (expected vs actual `RunnableBranch` path)
- **Schema Validity** (exact 3-key JSON schema compliance)
- **Stage Bound Accuracy** (broad vs narrow vs advanced stage counts)
- **Topic Grounding Score** (keyword alignment against expected domain concepts)
- **Average Latency (ms)**

Reports are written to `evaluation/reports/latest_report.json` and `evaluation/reports/latest_report.md`.

### 3.4 Caching using Redis (`src/cache.py`, `docker-compose.yml`)
- Primary backend: **Redis 7** via `redis.Redis.from_url(REDIS_URL)`.
- Cache keys are deterministic SHA-256 hashes of normalized skill + learner level + weekly hours + goal note + execution mode.
- Configurable TTL via `CACHE_TTL_SECONDS`.
- Exposes hits, misses, writes, errors, hit rate %, key listing, flush, and live speedup benchmark.
- Transparently falls back to a thread-safe in-memory TTL store when Redis server is not running locally.

### 3.5 Guardrails (`src/guardrails.py`)
- **Input Guardrails**: empty/whitespace, min/max length, English + Hinglish prompt injection detection, unsafe/harmful request blocking, promotional spam/URL/caps blocking, gibberish detection, PII redaction (email/phone) with warning.
- **Output Guardrails**: strict Pydantic v2 validation for the exact 3-key schema, secret/API-key/script-tag leakage blocking, LLM refusal-in-roadmap detection, stage/topic count bounds, literal skill grounding warning.

## Part C — Synthetic Data Notice
All 18 evaluation cases in `data/synthetic_test_cases.json` are **synthetically authored** to represent realistic learner inputs and adversarial edge cases. No private user data is included.
