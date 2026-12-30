# Project 1 — Submission Kit (GitHub, LinkedIn, Video & Discord)

Use this ready-to-customize checklist and template to complete all mandatory final submission steps before **5 January 2027**.

---

## 1. GitHub Upload Checklist (Step 4)
- [ ] Create a new public GitHub repository (suggested name: `pathforge-ai-learning-path-generator`).
- [ ] Verify `.env` is NOT committed (`.gitignore` already excludes `.env`, `*.key`, `*.pem`, logs, `__pycache__`).
- [ ] Push all project files including `README.md`, `app.py`, `src/`, `evaluation/`, `tests/`, `notebooks/`, `docs/`, `data/synthetic_test_cases.json`.
- [ ] Confirm `README.md` renders the Mermaid diagram cleanly on GitHub.
- [ ] Update the Demo / LinkedIn links inside `README.md` once published.

---

## 2. Video Presentation Script (Step 7 — ~3 to 5 minutes)

Record with OBS Studio or your preferred screen recorder + clear voice-over:

1. **0:00 – 0:30 | Introduction**
   - Introduce yourself, the internship (LLM Application Engineer – Innomatics Research Labs), and the project: **PathForge AI — Learning Path Generator**.
2. **0:30 – 1:00 | Problem Statement & Objectives**
   - Explain why learners get stuck jumping between unstructured resources.
   - Show the exact output JSON schema (`learning_stages`, `key_topics`, `learning_goal_summary`).
3. **1:00 – 1:50 | Workflow & Architecture**
   - Open the **Pipeline & Architecture** tab in Gradio (or `README.md` Mermaid diagram).
   - Walk through: Input Guardrails → Redis Cache → `RunnableParallel` (4 analysis chains) → `RunnableBranch` (conditional routing) → Step 9 Learning Plan Ticket → Output Guardrails → Langfuse.
4. **1:50 – 3:30 | Live Application Demo**
   - Generate **Data Science** (broad → 4 stages, visual timeline + exact JSON + Ticket).
   - Generate **Pandas** (narrow → 3 focused stages).
   - Generate **Quantum Error Correction** (advanced → 4 rigorous stages).
   - Test **Cache & Observability** tab: click **Run HIT vs MISS Benchmark** to prove caching speedup & show trace logs.
   - Test **Guardrails Lab** tab: run a prompt injection & spam example to show live blocking.
   - Open **Evaluation Dashboard** tab: run the 18-case suite and highlight Pass Rate, Guardrail Accuracy, Routing Accuracy, and Schema Validity.
5. **3:30 – 4:15 | Key Outcomes & Learnings**
   - Share what you learned about composing parallel LangChain chains, defending LLM apps with guardrails, tracing with Langfuse, caching with Redis, and evaluating outputs quantitatively.

---

## 3. LinkedIn Post Draft (Steps 6 & 8)

> **Remember:** Select the real LinkedIn profiles from the `@` mention dropdown when pasting!

```text
Excited to share my Project 1 completion as part of the LLM Application Engineer – Data Science Internship at @Innomatics Research Labs! 🚀

📌 Project: PathForge AI — Learning Path Generator

🎯 The Problem:
Learners often know *what* skill they want to learn, but struggle to break it into logical, manageable stages—jumping between scattered tutorials and missing key prerequisites.

💡 My Solution:
I built an end-to-end Generative AI application that takes any target skill or domain and produces a structured, stage-wise learning roadmap adhering strictly to a validated JSON schema (learning_stages, key_topics, learning_goal_summary) along with a visual timeline and actionable Learning Plan Ticket.

⚙️ Workflow & Architecture:
• Input Guardrails: Blocks prompt injections (English & Hinglish), spam/URLs, unsafe topics, gibberish, and redacts PII
• Caching (Redis): Deterministic SHA-256 cache keys with TTL and built-in HIT vs MISS benchmarking
• Parallel Analysis (RunnableParallel + RunnablePassthrough): Runs Scope, Domain, Safety & Prerequisites chains concurrently
• Conditional Routing (RunnableBranch): Dynamically routes broad skills (Data Science), narrow tools (Pandas), advanced topics (Quantum Error Correction), and vague queries to specialized chains
• Output Guardrails: Strict Pydantic v2 schema validation, secret/refusal-leak prevention & grounding checks
• Observability (Langfuse): Span-level trace tracking, latency, route metadata & token estimates
• Evaluation: Automated 18-case synthetic evaluation suite measuring pass rate, guardrail accuracy, routing accuracy & schema validity
• UI Deployment: Modern 5-tab interactive Gradio 5 Studio with JSON & Markdown export

🛠 Tech Stack: Python | LangChain LCEL | Google Gemini | Pydantic v2 | Grandalf | Gradio 5 | Redis | Langfuse

🔗 GitHub Repository: <paste-your-github-link>
🎥 Video Demo: <attach-video-or-paste-link>

Grateful for the guidance and support throughout this project:
@Innomatics Research Labs
@Yasoda Sreeram Kalluri (Trainer)
@Sonam Pawar (Mentor)
@Kalpana Katiki Reddy (CEO)
@Vishwanath Nyathani (Founder)
@Raghu Ram Aduri (Program Manager)
@Kanav Bansal (CTO)

#LLM #GenerativeAI #LangChain #DataScience #Gradio #Redis #Langfuse #AIengineering #InnomaticsResearchLabs
```

---

## 4. Discord Confirmation Format (Step 10)

```text
<Your Full Name> – completed all the steps in Project 1.
```

---

## 5. Final Form Checklist (Step 9)
- [ ] Full Name
- [ ] Registered Email ID
- [ ] Problem Statement: `Learning Path Generator`
- [ ] Workflow File Link (`notebooks/Learning_Path_Generator_Workflow.ipynb` or `docs/02_workflow_documentation.md` / LMS ZIP)
- [ ] LinkedIn Post Link (public & accessible)
- [ ] GitHub Repository Link (public & accessible)
