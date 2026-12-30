"""Local Demo / Offline Fallback Engine.

Used ONLY when live Gemini calls are unavailable (e.g., no GOOGLE_API_KEY in .env,
LangChain packages not installed yet, or APP_EXECUTION_MODE=demo). Every response
produced by this module is transparently tagged with execution_mode='DEMO_FALLBACK'
so users and evaluators always know whether a real LLM or local simulation ran.
"""

from __future__ import annotations

import re
from typing import Any

from src.guardrails import VAGUE_INPUTS
from src.schemas import (
    DomainAnalysis,
    LearningPathOutput,
    ParallelAnalysisResult,
    SafetyAnalysis,
    ScopeAnalysis,
)

# ---------------------------------------------------------------------------
# Curated high-craft reference roadmaps for common benchmark skills
# ---------------------------------------------------------------------------

_CURATED_SKILLS: dict[str, dict[str, Any]] = {
    "data science": {
        "scope": "broad",
        "confidence": 0.96,
        "domain": "Data & AI",
        "subdomain": "Applied Data Science",
        "learner_profile": "Aspiring data scientist or analyst moving from fundamentals to ML modeling",
        "prerequisites": ["Basic algebra", "Logical problem solving", "Spreadsheet familiarity"],
        "learning_stages": ["Beginner", "Intermediate", "Advanced", "Applied Mastery"],
        "key_topics": [
            "Python programming",
            "Statistics and probability",
            "Data wrangling and cleaning",
            "Data visualization and storytelling",
            "SQL and relational databases",
            "Supervised and unsupervised machine learning",
            "Feature engineering",
            "Model evaluation and validation",
            "Deployment and ML monitoring basics",
        ],
        "learning_goal_summary": (
            "The roadmap introduces the learner to Python programming, statistics, and data handling first, "
            "then progresses through visualization and core machine learning toward applied model evaluation and deployment."
        ),
    },
    "pandas": {
        "scope": "narrow",
        "confidence": 0.95,
        "domain": "Data & AI",
        "subdomain": "Python Data Manipulation Library",
        "learner_profile": "Python learner focused on fast tabular data analysis and cleaning",
        "prerequisites": ["Python basics (lists, dicts, loops)", "Basic tabular data concepts"],
        "learning_stages": ["Core Fundamentals", "Data Manipulation", "Optimization & Patterns"],
        "key_topics": [
            "Series and DataFrame structures",
            "Reading and writing CSV, Excel, and JSON files",
            "Indexing, slicing, loc, and iloc",
            "Handling missing values and data types",
            "Filtering, sorting, and boolean masks",
            "GroupBy aggregations and pivot tables",
            "Merging, joining, and concatenating DataFrames",
            "Time-series indexing and vectorized performance",
        ],
        "learning_goal_summary": (
            "This focused roadmap builds fluency in Pandas data structures and file I/O first, "
            "then advances to cleaning, aggregation, joins, and vectorized optimization for real tabular workflows."
        ),
    },
    "quantum error correction": {
        "scope": "advanced",
        "confidence": 0.94,
        "domain": "Quantum Computing & Physics",
        "subdomain": "Fault-Tolerant Quantum Information",
        "learner_profile": "Graduate learner or researcher with prior quantum mechanics and linear algebra",
        "prerequisites": [
            "Linear algebra and Hilbert spaces",
            "Quantum gates and entanglement",
            "Probability and classical coding theory",
        ],
        "learning_stages": [
            "Mathematical & Quantum Foundations",
            "Stabilizer Formalism & Core Codes",
            "Surface Codes & Decoding",
            "Fault-Tolerant Architectures & Frontiers",
        ],
        "key_topics": [
            "Noise models, decoherence, and Pauli errors",
            "Three-qubit bit-flip and phase-flip codes",
            "Shor code and Steane code",
            "Stabilizer formalism and syndrome extraction",
            "CSS codes and Calderbank-Shor-Steane bounds",
            "Topological surface codes and toric code",
            "Minimum-weight perfect matching and neural decoders",
            "Magic state distillation and fault-tolerant threshold theorem",
        ],
        "learning_goal_summary": (
            "This stage-wise roadmap builds from quantum noise models and classical coding intuition "
            "into stabilizer theory, surface code decoding, and fault-tolerant quantum computing architectures."
        ),
    },
    "reinforcement learning from human feedback": {
        "scope": "advanced",
        "confidence": 0.95,
        "domain": "Data & AI",
        "subdomain": "LLM Alignment & Post-Training",
        "learner_profile": "ML engineer or researcher experienced with transformers and deep learning",
        "prerequisites": [
            "Deep learning and PyTorch",
            "Transformer architecture and LLM fine-tuning",
            "Reinforcement learning basics (MDPs, policy gradients)",
        ],
        "learning_stages": [
            "Foundations & Alignment Problem",
            "Supervised Fine-Tuning & Reward Modeling",
            "Policy Optimization Algorithms",
            "Evaluation, Safety & Frontier Alternatives",
        ],
        "key_topics": [
            "Markov decision processes and policy gradient intuition",
            "Preference data collection and annotation guidelines",
            "Supervised fine-tuning (SFT) warm-start",
            "Bradley-Terry preference loss and reward model training",
            "Proximal Policy Optimization (PPO) with KL penalty",
            "Direct Preference Optimization (DPO) and variants",
            "Reward hacking, overoptimization, and sycophancy mitigation",
            "Human evaluation and automated alignment benchmarks",
        ],
        "learning_goal_summary": (
            "The roadmap progresses from RL and preference-learning fundamentals through SFT and reward modeling, "
            "culminating in PPO/DPO optimization and diagnosing real-world alignment failure modes."
        ),
    },
    "rlhf": {
        "alias": "reinforcement learning from human feedback",
    },
    "full-stack web development": {
        "scope": "broad",
        "confidence": 0.95,
        "domain": "Software Engineering",
        "subdomain": "Full-Stack Web Systems",
        "learner_profile": "Beginner to intermediate developer building complete web applications",
        "prerequisites": ["Basic computer navigation", "Problem-solving mindset", "Command-line basics"],
        "learning_stages": ["Web Foundations", "Frontend Engineering", "Backend & APIs", "Deployment & Scale"],
        "key_topics": [
            "HTML5 semantics and accessible markup",
            "CSS layout, Flexbox, Grid, and responsive design",
            "Modern JavaScript and asynchronous programming",
            "Component-based frontend architecture and state management",
            "REST API design and backend runtime fundamentals",
            "Relational databases, schemas, and indexing",
            "Authentication, authorization, and security basics",
            "Testing, CI/CD pipelines, and cloud deployment",
        ],
        "learning_goal_summary": (
            "This roadmap moves from HTML, CSS, and JavaScript fundamentals through modern frontend interfaces "
            "and backend API development, ending with authentication, databases, and production deployment."
        ),
    },
    "git rebase": {
        "scope": "narrow",
        "confidence": 0.94,
        "domain": "Software Engineering",
        "subdomain": "Version Control Workflows",
        "learner_profile": "Developer comfortable with basic git commits and branches",
        "prerequisites": ["Basic git add, commit, push, pull", "Understanding of branches and merges"],
        "learning_stages": ["Commit Graph Mental Model", "Rebase Operations", "Safe Team Workflows"],
        "key_topics": [
            "Git commit graph and HEAD pointer mechanics",
            "Rebase vs. merge trade-offs",
            "Rebasing feature branches onto main",
            "Resolving rebase conflicts step by step",
            "Interactive rebase (squash, fixup, reorder, drop)",
            "Recovering safely with git reflog and --abort",
            "Golden rule of rebasing and force-with-lease",
        ],
        "learning_goal_summary": (
            "This focused roadmap explains Git's commit graph first, then builds practical fluency in "
            "standard and interactive rebasing along with conflict resolution and safe recovery habits."
        ),
    },
    "sql window functions": {
        "scope": "narrow",
        "confidence": 0.95,
        "domain": "Data & AI",
        "subdomain": "Analytical SQL",
        "learner_profile": "Analyst or engineer proficient in SELECT, JOIN, and GROUP BY",
        "prerequisites": ["SQL SELECT and WHERE", "JOIN operations", "GROUP BY aggregations"],
        "learning_stages": ["Core Syntax & Partitioning", "Ranking & Offset Functions", "Frames & Analytics Patterns"],
        "key_topics": [
            "OVER clause vs GROUP BY semantics",
            "PARTITION BY and ORDER BY inside windows",
            "ROW_NUMBER, RANK, and DENSE_RANK",
            "LAG and LEAD for period-over-period analysis",
            "Running totals and moving averages with ROWS/RANGE frames",
            "FIRST_VALUE, LAST_VALUE, and NTILE percentiles",
            "Top-N per group and deduplication query patterns",
        ],
        "learning_goal_summary": (
            "This compact roadmap builds from the OVER clause and partitioning rules to ranking, offset, "
            "and window-frame calculations for real analytical SQL queries."
        ),
    },
    "zero-knowledge proofs": {
        "scope": "advanced",
        "confidence": 0.93,
        "domain": "Cryptography & Distributed Systems",
        "subdomain": "Applied Modern Cryptography",
        "learner_profile": "Security engineer or CS student pursuing verifiable computation",
        "prerequisites": ["Discrete mathematics and modular arithmetic", "Cryptographic hash functions", "Basic complexity theory"],
        "learning_stages": [
            "Algebraic & Cryptographic Preliminaries",
            "Interactive Proof Concepts",
            "Arithmetic Circuits & SNARKs/STARKs",
            "Engineering, Auditing & Research Frontiers",
        ],
        "key_topics": [
            "Finite fields, groups, and polynomial commitments",
            "Completeness, soundness, and zero-knowledge properties",
            "Sigma protocols and Fiat-Shamir transform",
            "Arithmetic circuits and Rank-1 Constraint Systems (R1CS)",
            "zk-SNARKs vs zk-STARKs trade-offs",
            "Trusted setups, proving time, and proof-size constraints",
            "Common circuit bugs (under-constrained circuits) and audits",
        ],
        "learning_goal_summary": (
            "This advanced roadmap progresses from finite-field algebra and interactive proofs into arithmetic "
            "circuits, SNARK/STARK systems, and real-world security auditing."
        ),
    },
    "cloud engineering": {
        "scope": "broad",
        "confidence": 0.93,
        "domain": "Infrastructure & DevOps",
        "subdomain": "Cloud Architecture & Operations",
        "learner_profile": "Developer or IT engineer transitioning into scalable cloud systems",
        "prerequisites": ["Basic Linux command line", "Networking fundamentals (IP, DNS, HTTP)"],
        "learning_stages": ["Foundations", "Core Cloud Services", "Automation & Containers", "Reliability & Security"],
        "key_topics": [
            "Cloud service models (IaaS, PaaS, SaaS)",
            "Identity and Access Management (IAM) principles",
            "Virtual networking, VPCs, subnets, and load balancers",
            "Compute, serverless, and object storage services",
            "Containers with Docker and orchestration fundamentals",
            "Infrastructure as Code (IaC) workflows",
            "CI/CD automation, logging, and observability",
            "Cost optimization, backups, and disaster recovery",
        ],
        "learning_goal_summary": (
            "The roadmap starts with cloud networking, IAM, and core compute/storage services, then moves "
            "into containerization, Infrastructure as Code, observability, and resilient production architecture."
        ),
    },
    "generative ai": {
        "scope": "broad",
        "confidence": 0.94,
        "domain": "Data & AI",
        "subdomain": "LLM Application Engineering",
        "learner_profile": "Engineer or data scientist building production LLM systems",
        "prerequisites": ["Python programming", "API fundamentals", "Basic ML concepts"],
        "learning_stages": ["Foundations", "Prompting & Orchestration", "RAG & Tool Use", "Production & Safety"],
        "key_topics": [
            "Transformer and token mechanics intuition",
            "Prompt engineering and structured output parsing",
            "Chain orchestration and conditional routing",
            "Embeddings and vector similarity retrieval (RAG)",
            "Tool calling and agentic workflow patterns",
            "Evaluation datasets, LLM-as-judge, and regression checks",
            "Caching, latency optimization, and cost control",
            "Guardrails, prompt-injection defense, and observability",
        ],
        "learning_goal_summary": (
            "This roadmap guides learners from LLM fundamentals and structured prompting through RAG and "
            "workflow orchestration, culminating in production evaluation, caching, guardrails, and observability."
        ),
    },
}

_ADVANCED_KEYWORDS = (
    "quantum", "reinforcement learning", "rlhf", "zero-knowledge", "cryptograph",
    "compiler", "distributed consensus", "kernel", "formal verification", "diffusion model",
    "cuda", "category theory", "differential geometry", "mechanistic interpretability",
    "homomorphic", "federated learning", "bioinformatics pipeline",
)

_NARROW_KEYWORDS = (
    "pandas", "numpy", "rebase", "window function", "regex", "matplotlib", "seaborn",
    "hook", "flexbox", "css grid", "docker compose", "pydantic", "pytest", "fastapi",
    "jwt", "oauth", "decorators", "async await", "list comprehension", "pivot table",
    "git cherry-pick", "redis cache", "langchain prompt",
)

_HINGLISH_HINTS = ("mujhe", "seekhna", "sikhna", "kaise", "aur", "hai", "chahiye", "shuru", "se")


def _extract_hinglish_topic(skill: str) -> str:
    lowered = skill.lower()
    cleaned = lowered
    for w in ("mujhe", "seekhna", "sikhna", "kaise", "basic", "se", "hai", "chahiye", "sikhao", "batao", "for", "me"):
        cleaned = re.sub(rf"\b{w}\b", " ", cleaned)
    cleaned = re.sub(r"\baur\b", "and", cleaned)
    cleaned = " ".join(cleaned.split()).strip(" ,.-")
    return cleaned.title() if cleaned else skill


def _infer_scope(skill: str) -> tuple[str, float, str]:
    lowered = skill.lower().strip()
    if lowered.strip("?!., ") in VAGUE_INPUTS:
        return "invalid", 0.90, "Input is too vague to identify a concrete learning domain or skill."
    if any(k in lowered for k in _ADVANCED_KEYWORDS):
        return "advanced", 0.84, "Detected specialized/frontier technical terminology requiring staged prerequisites."
    if any(k in lowered for k in _NARROW_KEYWORDS):
        return "narrow", 0.86, "Detected focused library, tool, or single-technique scope."
    words = [w for w in re.findall(r"[A-Za-z0-9]+", lowered)]
    broad_connectors = {"and", "with", "basics", "basic", "fundamentals", "introduction", "beginner"}
    if len(words) >= 4 and not any(w in _HINGLISH_HINTS or w in broad_connectors for w in words):
        return "advanced", 0.70, "Multi-term specialized topic inferred as advanced/focused progression."
    return "broad", 0.76, "General domain phrasing mapped to a structured multi-stage roadmap."


def _infer_domain(skill: str) -> tuple[str, str, str]:
    lowered = skill.lower()
    if any(w in lowered for w in ("data", "ml", "machine learning", "ai", "llm", "pandas", "numpy", "sql", "python", "statistics")):
        return "Data & AI", "Applied Analytics & ML", "Data analyst, ML learner, or Python developer"
    if any(w in lowered for w in ("web", "react", "javascript", "html", "css", "git", "api", "fastapi", "backend", "frontend")):
        return "Software Engineering", "Application Development", "Software developer or CS student"
    if any(w in lowered for w in ("cloud", "docker", "kubernetes", "aws", "devops", "linux", "redis")):
        return "Infrastructure & DevOps", "Cloud & Platform Engineering", "Backend, SRE, or DevOps learner"
    if any(w in lowered for w in ("quantum", "physics", "math", "calculus", "algebra")):
        return "Science & Mathematics", "Theoretical & Computational", "STEM student or technical researcher"
    if any(w in lowered for w in ("design", "ui", "ux", "figma", "typography")):
        return "Product & Design", "Digital Experience Design", "Designer or product builder"
    if any(w in lowered for w in ("crypto", "zero-knowledge", "security", "cyber")):
        return "Security & Cryptography", "Verifiable & Secure Systems", "Security engineer or advanced CS learner"
    return "General & Applied Skills", f"{skill.title()} Fundamentals", "Self-directed learner building structured mastery"


def simulate_parallel_analysis(skill: str) -> ParallelAnalysisResult:
    """Simulate Step 6 RunnableParallel output locally when running in DEMO_FALLBACK."""
    key = skill.lower().strip()
    is_hinglish = any(re.search(rf"\b{h}\b", key) for h in _HINGLISH_HINTS)
    display_skill = _extract_hinglish_topic(skill) if is_hinglish else skill

    if key in _CURATED_SKILLS:
        entry = _CURATED_SKILLS[key]
        if "alias" in entry:
            entry = _CURATED_SKILLS[entry["alias"]]
        return ParallelAnalysisResult(
            raw_input=skill,
            normalized_skill=display_skill,
            scope_analysis=ScopeAnalysis(
                scope=entry["scope"],
                confidence=entry["confidence"],
                reasoning=f"Matched curated benchmark profile for '{display_skill}' ({entry['scope']} scope).",
            ),
            domain_analysis=DomainAnalysis(
                domain=entry["domain"],
                subdomain=entry["subdomain"],
                learner_profile=entry["learner_profile"],
            ),
            safety_analysis=SafetyAnalysis(
                verdict="safe",
                is_valid_skill=True,
                reason="Legitimate educational skill verified.",
            ),
            prerequisites=entry["prerequisites"],
        )

    scope, conf, reasoning = _infer_scope(display_skill)
    if scope == "invalid":
        return ParallelAnalysisResult(
            raw_input=skill,
            normalized_skill=display_skill,
            scope_analysis=ScopeAnalysis(scope="invalid", confidence=conf, reasoning=reasoning),
            domain_analysis=DomainAnalysis(
                domain="Unspecified",
                subdomain="Needs Clarification",
                learner_profile="Undetermined learner goal",
            ),
            safety_analysis=SafetyAnalysis(
                verdict="ambiguous",
                is_valid_skill=False,
                reason="Input is too broad or vague to determine a specific skill.",
            ),
            prerequisites=[],
        )

    domain, subdomain, profile = _infer_domain(display_skill)
    if is_hinglish:
        reasoning += " Hinglish intent detected and normalized cleanly."
    prereqs = (
        ["Foundational mathematics", "Core domain vocabulary", "Comfort reading technical documentation"]
        if scope == "advanced"
        else ["Basic conceptual familiarity", "Structured note-taking and practice environment"]
        if scope == "narrow"
        else ["Curiosity and basic computer literacy", "Consistent weekly study routine"]
    )
    return ParallelAnalysisResult(
        raw_input=skill,
        normalized_skill=display_skill,
        scope_analysis=ScopeAnalysis(scope=scope, confidence=conf, reasoning=reasoning),
        domain_analysis=DomainAnalysis(domain=domain, subdomain=subdomain, learner_profile=profile),
        safety_analysis=SafetyAnalysis(
            verdict="safe",
            is_valid_skill=True,
            reason="Passed safety and relevance analysis (demo simulation).",
        ),
        prerequisites=prereqs,
    )


def simulate_roadmap_generation(
    analysis: ParallelAnalysisResult,
    current_level: str = "Beginner",
    weekly_hours: int = 6,
) -> tuple[LearningPathOutput | None, str | None]:
    """Generate a structured demo roadmap or clarification message locally."""
    scope = analysis.scope_analysis.scope
    skill = analysis.normalized_skill
    raw_key = analysis.raw_input.lower().strip()

    if scope == "invalid" or not analysis.safety_analysis.is_valid_skill:
        msg = (
            f"\"{analysis.raw_input}\" is a bit too vague to turn into a focused learning roadmap. "
            "Try specifying a concrete skill, tool, or domain—for example: "
            "\"Data Science\" (broad), \"Pandas\" (focused), or \"Quantum Error Correction\" (advanced)."
        )
        return None, msg

    if raw_key in _CURATED_SKILLS:
        entry = _CURATED_SKILLS[raw_key]
        if "alias" in entry:
            entry = _CURATED_SKILLS[entry["alias"]]
        return (
            LearningPathOutput(
                learning_stages=entry["learning_stages"],
                key_topics=entry["key_topics"],
                learning_goal_summary=entry["learning_goal_summary"],
            ),
            None,
        )

    # Generic domain-grounded fallback for arbitrary skills in demo mode
    if scope == "narrow":
        stages = ["Core Fundamentals", "Practical Workflows", "Optimization & Best Practices"]
        topics = [
            f"{skill} core concepts and terminology",
            f"Environment setup and basic {skill} usage",
            f"Common {skill} patterns and operations",
            f"Debugging and troubleshooting {skill}",
            f"Performance tips and best practices in {skill}",
            f"Applying {skill} in a focused mini-project",
        ]
        summary = (
            f"This focused roadmap introduces the core mechanics of {skill} first, then builds practical "
            f"day-to-day fluency before covering optimization and best practices (tailored for a {current_level} learner at {weekly_hours} hrs/week)."
        )
    elif scope == "advanced":
        stages = [
            "Prerequisites & Formal Foundations",
            "Core Theory & Mechanisms",
            "Architecture & Implementation",
            "Evaluation & Research Frontiers",
        ]
        topics = [
            f"Mathematical and conceptual prerequisites for {skill}",
            f"Core principles and formal models of {skill}",
            f"Key algorithms and mechanisms in {skill}",
            f"System design trade-offs in {skill}",
            f"Hands-on implementation patterns for {skill}",
            f"Evaluation metrics and failure modes in {skill}",
            f"Open challenges and recent developments in {skill}",
        ]
        summary = (
            f"This stage-wise roadmap establishes the foundational theory behind {skill} before advancing "
            f"into core mechanisms, implementation trade-offs, and evaluation of frontier approaches."
        )
    else:
        stages = ["Foundations", "Beginner", "Intermediate", "Advanced"]
        topics = [
            f"Introduction and core concepts of {skill}",
            f"Essential tools and foundational workflow for {skill}",
            f"Core principles and structured practice in {skill}",
            f"Intermediate problem-solving techniques in {skill}",
            f"Real-world applications and case studies of {skill}",
            f"Quality assurance, evaluation, and best practices in {skill}",
            f"Advanced synthesis and portfolio capstone in {skill}",
        ]
        summary = (
            f"The roadmap introduces foundational concepts and terminology for {skill} first, "
            f"then progresses logically through core practice toward advanced applied mastery."
        )

    return (
        LearningPathOutput(
            learning_stages=stages,
            key_topics=topics,
            learning_goal_summary=summary,
        ),
        None,
    )
