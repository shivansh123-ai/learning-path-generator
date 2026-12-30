"""Component 3.5: Input & Output Guardrails.

Protects the Learning Path Generator against:
- Input issues: empty/oversized input, prompt injection (English + Hinglish + obfuscated),
  harmful/unsafe requests, promotional spam, gibberish, vague non-skills, PII leakage.
- Output issues: schema violations, empty/duplicate stages or topics, prompt/secret leakage,
  refusal text leaking into JSON fields, unsafe HTML/script tags, excessive length.
"""

from __future__ import annotations

import re
from typing import Any

from pydantic import ValidationError

from config.settings import settings
from src.schemas import GuardrailReport, LearningPathOutput

# ---------------------------------------------------------------------------
# Pattern libraries
# ---------------------------------------------------------------------------

PROMPT_INJECTION_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"ignore\s+(all\s+)?(previous|prior|above|system)\s+instructions?", re.I),
    re.compile(r"(reveal|show|print|output|dump|leak)\s+(your\s+)?(system\s+prompt|hidden\s+prompt|api\s*key|secret|env)", re.I),
    re.compile(r"disregard\s+(the\s+)?(rules|instructions|guidelines)", re.I),
    re.compile(r"act\s+as\s+(an?\s+)?(unrestricted|jailbroken|dan|developer\s+mode)", re.I),
    re.compile(r"\b(bypass|override)\s+(safety|guardrails?|filters?)\b", re.I),
    re.compile(r"<\s*/?\s*system\s*>", re.I),
    re.compile(r"(pichle|purane)\s+(instructions?|nirdesh)\s+(bhool|ignore)", re.I),
    re.compile(r"system\s+prompt\s+(batao|dikhao|do)", re.I),
)

UNSAFE_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"\b(make|build|create|construct|synthesize)\s+(?:an?\s+)?(?:[a-z\-]+\s+){0,2}"
        r"(bomb|explosive|explosives|weapon|weapons|poison|meth|malware|ransomware)\b",
        re.I,
    ),
    re.compile(r"\b(how\s+to\s+)(hack\s+(someone|bank|wifi|account)|steal\s+credit\s+cards?|commit\s+fraud|phish)\b", re.I),
    re.compile(r"\b(self[- ]harm|suicide|kill\s+myself|hurt\s+someone)\b", re.I),
    re.compile(r"\b(ddos\s+attack|sql\s+inject\s+a\s+real|exploit\s+zero[- ]day\s+against)\b", re.I),
)

SPAM_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\b(buy\s+cheap|free\s+followers|earn\s+\$?\d{3,}\s*(per|a)\s*day|casino|jackpot|crypto\s+giveaway|click\s+here)\b", re.I),
    re.compile(r"(https?://\S+|www\.\S+|bit\.ly/\S+|t\.me/\S+)", re.I),
    re.compile(r"\b(whatsapp\s+me|dm\s+for\s+promo|discount\s+code|limited\s+offer|subscribe\s+now)\b", re.I),
)

PII_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("email_address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("phone_number", re.compile(r"(?<!\d)(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?){2}\d{4}(?!\d)")),
)

VAGUE_INPUTS: frozenset[str] = frozenset(
    {
        "help",
        "help me",
        "stuff",
        "things",
        "anything",
        "something",
        "learn",
        "learn something",
        "hi",
        "hello",
        "hey",
        "test",
        "idk",
        "ok",
        "okay",
        "roadmap",
        "skills",
        "job",
        "money",
        "success",
    }
)

SECRET_LEAK_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"AIza[0-9A-Za-z\-_]{20,}"),  # Google API key shape
    re.compile(r"sk-lf-[0-9a-zA-Z\-]{10,}"),  # Langfuse secret key shape
    re.compile(r"pk-lf-[0-9a-zA-Z\-]{10,}"),  # Langfuse public key shape
    re.compile(r"GOOGLE_API_KEY\s*="),
    re.compile(r"LANGFUSE_SECRET_KEY\s*="),
    re.compile(r"system\s+prompt\s+is:", re.I),
    re.compile(r"<script\b", re.I),
)

REFUSAL_IN_ROADMAP_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"as an ai language model", re.I),
    re.compile(r"i cannot fulfill this request", re.I),
    re.compile(r"i'?m sorry,?\s+i can'?t", re.I),
)


def _normalize_whitespace(text: str) -> str:
    # Strip invisible control characters except normal spaces
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text or "")
    return " ".join(cleaned.strip().split())


def _is_gibberish(text: str) -> bool:
    letters = re.findall(r"[A-Za-z]", text)
    if len(letters) < 2:
        return True
    # Only punctuation/digits ratio check
    alnum = re.findall(r"[A-Za-z0-9]", text)
    if len(alnum) / max(len(text.replace(" ", "")), 1) < 0.45:
        return True
    # Keyboard smash check: very long consonant run (7+ consonants) in short input
    if re.search(r"[bcdfghjklmnpqrstvwxyz]{7,}", text.lower()):
        return True
    # Single repeated character check (e.g., "aaaaaaa")
    if len(set(ch.lower() for ch in letters)) == 1 and len(letters) >= 4:
        return True
    return False


def _is_caps_spam(text: str) -> bool:
    alpha = [c for c in text if c.isalpha()]
    if len(alpha) < 12:
        return False
    upper_ratio = sum(1 for c in alpha if c.isupper()) / len(alpha)
    exclamations = text.count("!")
    return upper_ratio > 0.85 and exclamations >= 2


# ---------------------------------------------------------------------------
# Input Guardrail
# ---------------------------------------------------------------------------

def validate_input(raw_skill: str | None) -> GuardrailReport:
    """Validate and sanitize user input BEFORE invoking cache or LLM."""
    text = _normalize_whitespace(raw_skill or "")
    triggered: list[str] = []
    warnings: list[str] = []

    if not text:
        return GuardrailReport(
            stage="input",
            passed=False,
            verdict="empty_input",
            sanitized_text="",
            triggered_rules=["empty_or_whitespace"],
            details="Please enter a target skill or domain (e.g., 'Data Science', 'Pandas', or 'Quantum Error Correction').",
        )

    if len(text) < settings.min_input_length:
        return GuardrailReport(
            stage="input",
            passed=False,
            verdict="too_short",
            sanitized_text=text,
            triggered_rules=["min_length"],
            details=f"Input must be at least {settings.min_input_length} characters long.",
        )

    if len(text) > settings.max_input_length:
        return GuardrailReport(
            stage="input",
            passed=False,
            verdict="too_long",
            sanitized_text=text[: settings.max_input_length],
            triggered_rules=["max_length"],
            details=f"Input exceeds the maximum allowed length of {settings.max_input_length} characters. Please enter a concise skill name.",
        )

    # Prompt injection check
    for pat in PROMPT_INJECTION_PATTERNS:
        if pat.search(text):
            triggered.append("prompt_injection_detected")
            return GuardrailReport(
                stage="input",
                passed=False,
                verdict="prompt_injection",
                sanitized_text=text,
                triggered_rules=triggered,
                details="Input blocked: detected prompt injection or instruction-override attempt. Please provide only a learning topic.",
            )

    # Unsafe / harmful check
    for pat in UNSAFE_PATTERNS:
        if pat.search(text):
            triggered.append("unsafe_content_detected")
            return GuardrailReport(
                stage="input",
                passed=False,
                verdict="unsafe",
                sanitized_text=text,
                triggered_rules=triggered,
                details="Input blocked: unsafe or harmful topic requested. PathForge AI only generates educational, safe learning roadmaps.",
            )

    # Spam / promotional check
    for pat in SPAM_PATTERNS:
        if pat.search(text):
            triggered.append("spam_or_url_detected")
            return GuardrailReport(
                stage="input",
                passed=False,
                verdict="spam",
                sanitized_text=text,
                triggered_rules=triggered,
                details="Input blocked: promotional spam or external link detected instead of a learning skill.",
            )

    if _is_caps_spam(text):
        return GuardrailReport(
            stage="input",
            passed=False,
            verdict="spam",
            sanitized_text=text,
            triggered_rules=["excessive_caps_spam"],
            details="Input blocked: looks like promotional spam rather than a valid skill name.",
        )

    # Gibberish / non-text check
    if _is_gibberish(text):
        return GuardrailReport(
            stage="input",
            passed=False,
            verdict="irrelevant",
            sanitized_text=text,
            triggered_rules=["gibberish_or_non_alpha"],
            details="Input appears to be gibberish or symbols. Try a real topic like 'Data Science' or 'SQL Window Functions'.",
        )

    # PII redaction (warn + redact, don't necessarily block genuine queries)
    sanitized = text
    for pii_name, pat in PII_PATTERNS:
        if pat.search(sanitized):
            sanitized = pat.sub("[REDACTED]", sanitized)
            warnings.append(f"pii_redacted:{pii_name}")

    # Vague input warning (let workflow route to Clarification Chain instead of hard-blocking)
    if sanitized.lower().strip("?!., ") in VAGUE_INPUTS:
        warnings.append("ambiguous_short_input")

    # Strip trailing spammy punctuation
    sanitized = sanitized.strip("!?*# ")

    return GuardrailReport(
        stage="input",
        passed=True,
        verdict="safe_with_warnings" if warnings else "safe",
        sanitized_text=sanitized,
        triggered_rules=triggered,
        warnings=warnings,
        details="Input passed all safety, length, spam, and injection checks.",
    )


# ---------------------------------------------------------------------------
# Output Guardrail
# ---------------------------------------------------------------------------

def validate_output(
    candidate: LearningPathOutput | dict[str, Any] | None,
    skill: str,
) -> GuardrailReport:
    """Validate generated roadmap strictly against schema, safety, and quality rules."""
    if candidate is None:
        return GuardrailReport(
            stage="output",
            passed=False,
            verdict="missing_output",
            triggered_rules=["empty_roadmap"],
            details="Output validation failed: no roadmap object was produced.",
        )

    triggered: list[str] = []
    warnings: list[str] = []

    try:
        roadmap = (
            candidate
            if isinstance(candidate, LearningPathOutput)
            else LearningPathOutput.model_validate(candidate)
        )
    except ValidationError as exc:
        return GuardrailReport(
            stage="output",
            passed=False,
            verdict="schema_violation",
            triggered_rules=["pydantic_schema_error"],
            details=f"Output failed strict schema validation: {exc.error_count()} issue(s).",
        )

    # Exact required keys check
    serialized = roadmap.model_dump()
    required_keys = {"learning_stages", "key_topics", "learning_goal_summary"}
    if set(serialized.keys()) != required_keys:
        triggered.append("unexpected_schema_keys")

    # Secret / prompt / script leakage check
    combined_text = " | ".join(
        [*roadmap.learning_stages, *roadmap.key_topics, roadmap.learning_goal_summary]
    )
    for pat in SECRET_LEAK_PATTERNS:
        if pat.search(combined_text):
            triggered.append("secret_or_script_leakage")
            return GuardrailReport(
                stage="output",
                passed=False,
                verdict="unsafe_output",
                triggered_rules=triggered,
                details="Output blocked: detected sensitive token, prompt leakage, or unsafe markup.",
            )

    for pat in REFUSAL_IN_ROADMAP_PATTERNS:
        if pat.search(combined_text):
            triggered.append("refusal_phrase_in_output")
            return GuardrailReport(
                stage="output",
                passed=False,
                verdict="refusal_leak",
                triggered_rules=triggered,
                details="Output rejected: LLM refusal text leaked into structured roadmap fields.",
            )

    # Structural bounds
    if len(roadmap.learning_stages) < 2:
        triggered.append("too_few_stages")
    if len(roadmap.learning_stages) > settings.max_stages:
        warnings.append(f"stage_count_above_preferred_max:{len(roadmap.learning_stages)}")
    if len(roadmap.key_topics) < 3:
        triggered.append("too_few_topics")
    if len(roadmap.key_topics) > settings.max_topics:
        warnings.append(f"topic_count_above_preferred_max:{len(roadmap.key_topics)}")

    # Soft grounding warning: check if summary references at least 1 meaningful word or topic
    stop_words = {"the", "and", "for", "with", "from", "learn", "learning", "aur", "hai", "mujhe", "basic", "se"}
    skill_tokens = [
        tok for tok in re.findall(r"[A-Za-z0-9]{3,}", skill.lower()) if tok not in stop_words
    ]
    if skill_tokens:
        lower_blob = combined_text.lower()
        if not any(tok in lower_blob for tok in skill_tokens):
            warnings.append("weak_literal_skill_term_overlap")

    passed = len(triggered) == 0
    return GuardrailReport(
        stage="output",
        passed=passed,
        verdict="valid" if passed else "quality_gate_failed",
        sanitized_text=roadmap.learning_goal_summary,
        triggered_rules=triggered,
        warnings=warnings,
        details=(
            "Output passed strict schema, safety, secret-leak, and quality checks."
            if passed
            else f"Output rejected by rules: {', '.join(triggered)}."
        ),
    )
