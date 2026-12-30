"""Modern, high-contrast Deep Midnight AI Studio HTML & CSS renderers for Gradio 5."""

from __future__ import annotations

import html
import urllib.parse
from typing import Any

from src.schemas import GuardrailReport, PipelineResponse

# ---------------------------------------------------------------------------
# Unified Dark AI Studio Design System CSS
# Overrides Gradio theme vars for BOTH light & dark browser preferences so
# text, tabs, inputs, labels, and cards NEVER clash or become invisible.
# ---------------------------------------------------------------------------

CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

:root, .dark, body, gradio-app {
  --pf-bg: #080c15;
  --pf-surface: #0f1625;
  --pf-surface-2: #151e32;
  --pf-surface-3: #1b2640;
  --pf-border: rgba(148, 163, 184, 0.16);
  --pf-border-strong: rgba(148, 163, 184, 0.28);
  --pf-text: #f8fafc;
  --pf-text-soft: #cbd5e1;
  --pf-muted: #94a3b8;
  --pf-primary: #6366f1;
  --pf-primary-soft: #818cf8;
  --pf-cyan: #22d3ee;
  --pf-emerald: #34d399;
  --pf-amber: #fbbf24;
  --pf-rose: #fb7185;
  --pf-radius: 14px;

  /* Override Gradio internal variables globally */
  --body-background-fill: #080c15 !important;
  --background-fill-primary: #0f1625 !important;
  --background-fill-secondary: #151e32 !important;
  --block-background-fill: #0f1625 !important;
  --block-border-color: rgba(148, 163, 184, 0.16) !important;
  --block-label-background-fill: transparent !important;
  --block-label-text-color: #94a3b8 !important;
  --block-title-background-fill: transparent !important;
  --block-title-text-color: #e2e8f0 !important;
  --body-text-color: #e2e8f0 !important;
  --body-text-color-subdued: #94a3b8 !important;
  --input-background-fill: #0b1120 !important;
  --input-border-color: rgba(148, 163, 184, 0.22) !important;
  --input-border-color-focus: #6366f1 !important;
  --input-placeholder-color: #64748b !important;
  --border-color-primary: rgba(148, 163, 184, 0.18) !important;
  --border-color-accent: #6366f1 !important;
  --button-secondary-background-fill: #1b2640 !important;
  --button-secondary-background-fill-hover: #243252 !important;
  --button-secondary-text-color: #e2e8f0 !important;
  --button-secondary-border-color: rgba(148, 163, 184, 0.22) !important;
  --table-odd-background-fill: #0f1625 !important;
  --table-even-background-fill: #131c2e !important;
  --table-border-color: rgba(148, 163, 184, 0.14) !important;
  --checkbox-background-color: #0b1120 !important;
  --checkbox-border-color: rgba(148, 163, 184, 0.35) !important;
  --checkbox-label-text-color: #cbd5e1 !important;
  --slider-color: #6366f1 !important;
  --panel-background-fill: #0f1625 !important;
}

html, body {
  background: radial-gradient(circle at 12% 0%, rgba(99, 102, 241, 0.14), transparent 36%),
              radial-gradient(circle at 88% 4%, rgba(6, 182, 212, 0.10), transparent 34%),
              #080c15 !important;
  color: #e2e8f0 !important;
}

.gradio-container {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
  max-width: 1360px !important;
  margin: 0 auto !important;
  padding: 18px 20px 28px 20px !important;
  background: transparent !important;
  color: #e2e8f0 !important;
}

footer { display: none !important; }

/* Clean Form Panels & Labels */
.gradio-container label span,
.gradio-container .block > label > span,
.gradio-container fieldset legend {
  background: transparent !important;
  color: #94a3b8 !important;
  font-size: 11.5px !important;
  font-weight: 700 !important;
  letter-spacing: 0.04em !important;
  text-transform: uppercase !important;
  border: none !important;
  box-shadow: none !important;
  padding: 0 0 4px 0 !important;
}

.gradio-container input[type="text"],
.gradio-container input[type="number"],
.gradio-container textarea,
.gradio-container select {
  background: #0b1120 !important;
  color: #f8fafc !important;
  border: 1px solid rgba(148, 163, 184, 0.22) !important;
  border-radius: 10px !important;
  font-size: 14px !important;
}

.gradio-container input:focus,
.gradio-container textarea:focus {
  border-color: #6366f1 !important;
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.20) !important;
}

/* Panels / Groups / Accordions */
.pf-panel-card {
  background: #0f1625 !important;
  border: 1px solid rgba(148, 163, 184, 0.16) !important;
  border-radius: 16px !important;
  padding: 16px !important;
  box-shadow: 0 8px 28px rgba(0, 0, 0, 0.22) !important;
}

.gradio-container .accordion {
  background: #0f1625 !important;
  border: 1px solid rgba(148, 163, 184, 0.15) !important;
  border-radius: 12px !important;
}

.gradio-container .accordion > button {
  color: #e2e8f0 !important;
  font-weight: 600 !important;
  background: transparent !important;
}

/* Tabs — High Contrast Always */
.gradio-container .tab-nav,
.gradio-container div[role="tablist"] {
  border-bottom: 1px solid rgba(148, 163, 184, 0.16) !important;
  gap: 6px !important;
  padding-bottom: 2px !important;
  margin-bottom: 14px !important;
  background: transparent !important;
}

.gradio-container .tab-nav button,
.gradio-container button[role="tab"] {
  color: #94a3b8 !important;
  background: transparent !important;
  border: none !important;
  border-bottom: 2.5px solid transparent !important;
  font-size: 13.5px !important;
  font-weight: 600 !important;
  padding: 9px 14px !important;
  border-radius: 8px 8px 0 0 !important;
  transition: all 0.15s ease !important;
}

.gradio-container .tab-nav button:hover,
.gradio-container button[role="tab"]:hover {
  color: #f8fafc !important;
  background: rgba(148, 163, 184, 0.08) !important;
}

.gradio-container .tab-nav button.selected,
.gradio-container button[role="tab"][aria-selected="true"] {
  color: #a5b4fc !important;
  background: rgba(99, 102, 241, 0.10) !important;
  border-bottom: 2.5px solid #6366f1 !important;
  font-weight: 700 !important;
}

/* Markdown & Prose Contrast */
.gradio-container .prose,
.gradio-container .prose p,
.gradio-container .prose li,
.gradio-container .prose h1,
.gradio-container .prose h2,
.gradio-container .prose h3,
.gradio-container .prose h4,
.gradio-container .prose h5 {
  color: #e2e8f0 !important;
}

.gradio-container .prose code {
  background: rgba(99, 102, 241, 0.18) !important;
  color: #c7d2fe !important;
  border: 1px solid rgba(99, 102, 241, 0.28) !important;
  padding: 1px 6px !important;
  border-radius: 6px !important;
  font-family: 'JetBrains Mono', monospace !important;
  font-size: 12px !important;
}

/* Dataframes / Examples Table */
.gradio-container table {
  color: #e2e8f0 !important;
  background: #0f1625 !important;
  border-color: rgba(148, 163, 184, 0.16) !important;
}
.gradio-container thead th {
  background: #151e32 !important;
  color: #cbd5e1 !important;
  font-size: 11.5px !important;
  text-transform: uppercase !important;
  letter-spacing: 0.04em !important;
  border-color: rgba(148, 163, 184, 0.16) !important;
}
.gradio-container tbody tr {
  background: #0f1625 !important;
  color: #e2e8f0 !important;
}
.gradio-container tbody tr:hover {
  background: rgba(99, 102, 241, 0.12) !important;
}

/* Primary Buttons */
.pf-btn-primary button, button.pf-btn-primary {
  background: linear-gradient(135deg, #4f46e5 0%, #6366f1 55%, #0ea5e9 100%) !important;
  color: #ffffff !important;
  border: none !important;
  font-weight: 700 !important;
  font-size: 14px !important;
  padding: 11px 18px !important;
  border-radius: 11px !important;
  box-shadow: 0 6px 20px rgba(79, 70, 229, 0.38) !important;
  transition: transform 0.14s ease, box-shadow 0.14s ease !important;
}
.pf-btn-primary button:hover, button.pf-btn-primary:hover {
  transform: translateY(-1px) !important;
  box-shadow: 0 10px 26px rgba(99, 102, 241, 0.48) !important;
}

/* Scenario Chips (Gradio Examples) */
.gradio-container .gallery-item,
.gradio-container button.example {
  background: #151e32 !important;
  color: #cbd5e1 !important;
  border: 1px solid rgba(148, 163, 184, 0.18) !important;
  border-radius: 9px !important;
}

/* ── Hero Header ─────────────────────────────────────────────────────────── */
.pf-hero {
  background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #172554 100%);
  color: #f8fafc;
  border-radius: 20px;
  padding: 24px 30px;
  margin-bottom: 16px;
  box-shadow: 0 18px 46px rgba(0, 0, 0, 0.38), inset 0 1px 0 rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(129, 140, 248, 0.25);
  position: relative;
  overflow: hidden;
}

.pf-hero::after {
  content: "";
  position: absolute;
  top: -60px;
  right: -60px;
  width: 260px;
  height: 260px;
  background: radial-gradient(circle, rgba(34, 211, 238, 0.18), transparent 70%);
  pointer-events: none;
}

.pf-hero-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 18px;
  flex-wrap: wrap;
  position: relative;
  z-index: 1;
}

.pf-brand {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 6px;
}

.pf-logo-badge {
  width: 42px;
  height: 42px;
  border-radius: 12px;
  background: linear-gradient(135deg, #6366f1 0%, #06b6d4 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  font-weight: 800;
  color: #ffffff;
  box-shadow: 0 6px 18px rgba(99, 102, 241, 0.45);
}

.pf-hero h1 {
  margin: 0;
  font-size: 25px;
  font-weight: 800;
  letter-spacing: -0.025em;
  color: #ffffff;
}

.pf-hero-sub {
  margin: 4px 0 0 0;
  font-size: 13.5px;
  line-height: 1.5;
  color: #cbd5e1;
  max-width: 720px;
}

.pf-status-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}

.pf-pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 11.5px;
  font-weight: 600;
  padding: 6px 12px;
  border-radius: 999px;
  background: rgba(15, 23, 42, 0.65);
  color: #e2e8f0;
  border: 1px solid rgba(148, 163, 184, 0.24);
  backdrop-filter: blur(8px);
  white-space: nowrap;
}

.pf-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
}
.pf-dot-green { background: #34d399; box-shadow: 0 0 8px #34d399; }
.pf-dot-amber { background: #fbbf24; box-shadow: 0 0 8px #fbbf24; }
.pf-dot-blue  { background: #38bdf8; box-shadow: 0 0 8px #38bdf8; }

/* ── Telemetry Strip ─────────────────────────────────────────────────────── */
.pf-telemetry-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 10px;
  margin-bottom: 14px;
}

.pf-metric-box {
  background: #131c2e;
  border: 1px solid rgba(148, 163, 184, 0.16);
  border-radius: 12px;
  padding: 12px 14px;
}

.pf-metric-label {
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: #94a3b8;
  margin-bottom: 4px;
}

.pf-metric-value {
  font-size: 13.5px;
  font-weight: 700;
  color: #f8fafc;
  font-family: 'JetBrains Mono', monospace;
  word-break: break-word;
}

.pf-metric-sub {
  font-size: 11px;
  color: #94a3b8;
  margin-top: 3px;
}

/* ── Badges ──────────────────────────────────────────────────────────────── */
.pf-badge {
  display: inline-flex;
  align-items: center;
  font-size: 11px;
  font-weight: 700;
  padding: 3px 10px;
  border-radius: 999px;
  letter-spacing: 0.03em;
}
.pf-badge-indigo  { background: rgba(99, 102, 241, 0.22); color: #c7d2fe; border: 1px solid rgba(129, 140, 248, 0.35); }
.pf-badge-emerald { background: rgba(16, 185, 129, 0.20); color: #6ee7b7; border: 1px solid rgba(52, 211, 153, 0.35); }
.pf-badge-amber   { background: rgba(245, 158, 11, 0.20); color: #fcd34d; border: 1px solid rgba(251, 191, 36, 0.35); }
.pf-badge-rose    { background: rgba(244, 63, 94, 0.20);  color: #fda4af; border: 1px solid rgba(251, 113, 133, 0.35); }
.pf-badge-sky     { background: rgba(14, 165, 233, 0.20); color: #7dd3fc; border: 1px solid rgba(56, 189, 248, 0.35); }
.pf-badge-slate   { background: rgba(148, 163, 184, 0.16); color: #e2e8f0; border: 1px solid rgba(148, 163, 184, 0.24); }

/* ── Summary Banner ──────────────────────────────────────────────────────── */
.pf-summary-banner {
  background: linear-gradient(135deg, rgba(79, 70, 229, 0.20) 0%, rgba(6, 182, 212, 0.12) 100%);
  border: 1px solid rgba(129, 140, 248, 0.32);
  border-radius: 15px;
  padding: 18px 20px;
  margin-bottom: 16px;
}

.pf-summary-heading {
  font-size: 20px;
  font-weight: 800;
  color: #ffffff;
  margin: 0 0 8px 0;
  display: flex;
  align-items: center;
  gap: 9px;
  flex-wrap: wrap;
}

.pf-summary-text {
  margin: 0;
  font-size: 13.8px;
  line-height: 1.6;
  color: #e2e8f0;
}

.pf-prereq-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  margin-top: 7px;
}

.pf-prereq-chip {
  font-size: 11.5px;
  font-weight: 600;
  background: rgba(245, 158, 11, 0.16);
  color: #fde68a;
  border: 1px solid rgba(251, 191, 36, 0.32);
  padding: 4px 10px;
  border-radius: 999px;
}

/* ── Stage Timeline Cards ────────────────────────────────────────────────── */
.pf-timeline {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-top: 10px;
}

.pf-stage-card {
  display: grid;
  grid-template-columns: 46px 1fr;
  gap: 14px;
  background: #131c2e;
  border: 1px solid rgba(148, 163, 184, 0.16);
  border-left: 4px solid #6366f1;
  border-radius: 14px;
  padding: 16px 18px;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.22);
  transition: transform 0.15s ease, border-color 0.15s ease;
}

.pf-stage-card:hover {
  transform: translateY(-1px);
  border-color: rgba(129, 140, 248, 0.35);
}

.pf-stage-card.pf-stage-alt-1 { border-left-color: #22d3ee; }
.pf-stage-card.pf-stage-alt-2 { border-left-color: #a78bfa; }
.pf-stage-card.pf-stage-alt-3 { border-left-color: #34d399; }
.pf-stage-card.pf-stage-alt-4 { border-left-color: #fbbf24; }

.pf-stage-num {
  width: 38px;
  height: 38px;
  border-radius: 11px;
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.30), rgba(34, 211, 238, 0.18));
  border: 1px solid rgba(129, 140, 248, 0.35);
  color: #e0e7ff;
  font-weight: 800;
  font-size: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: 'JetBrains Mono', monospace;
}

.pf-stage-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.pf-stage-title {
  font-size: 16px;
  font-weight: 700;
  color: #ffffff;
}

.pf-stage-meta {
  font-size: 11.5px;
  font-weight: 600;
  color: #a5b4fc;
  background: rgba(99, 102, 241, 0.15);
  border: 1px solid rgba(129, 140, 248, 0.25);
  padding: 2px 9px;
  border-radius: 999px;
  font-family: 'JetBrains Mono', monospace;
}

.pf-stage-obj {
  font-size: 12.8px;
  color: #94a3b8;
  margin: 5px 0 11px 0;
  line-height: 1.45;
}

.pf-topic-list {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}

.pf-topic-chip {
  font-size: 12px;
  font-weight: 500;
  background: #0b1120;
  color: #e2e8f0;
  border: 1px solid rgba(148, 163, 184, 0.22);
  padding: 5px 11px;
  border-radius: 8px;
}

/* ── Ticket Card ─────────────────────────────────────────────────────────── */
.pf-card {
  background: #131c2e;
  border: 1px solid rgba(148, 163, 184, 0.16);
  border-radius: 14px;
  padding: 18px 20px;
  margin-top: 14px;
}

.pf-card-title {
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #94a3b8;
  margin-bottom: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.pf-ticket-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
  gap: 9px;
}

.pf-ticket-kv {
  background: #0b1120;
  border: 1px solid rgba(148, 163, 184, 0.15);
  border-radius: 10px;
  padding: 10px 12px;
}

.pf-ticket-k {
  font-size: 10px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #94a3b8;
}

.pf-ticket-v {
  font-size: 12.8px;
  font-weight: 600;
  color: #f8fafc;
  margin-top: 3px;
}

/* ── Alerts ──────────────────────────────────────────────────────────────── */
.pf-alert {
  border-radius: 13px;
  padding: 15px 18px;
  border: 1px solid transparent;
  margin-bottom: 12px;
}
.pf-alert-danger {
  background: rgba(244, 63, 94, 0.14);
  border-color: rgba(251, 113, 133, 0.35);
  color: #ffe4e6;
}
.pf-alert-warn {
  background: rgba(245, 158, 11, 0.13);
  border-color: rgba(251, 191, 36, 0.35);
  color: #fef3c7;
}
.pf-alert-info {
  background: rgba(14, 165, 233, 0.13);
  border-color: rgba(56, 189, 248, 0.32);
  color: #e0f2fe;
}
.pf-alert h3 {
  margin: 0 0 6px 0;
  font-size: 15.5px;
  font-weight: 700;
  color: #ffffff;
}
.pf-alert p {
  margin: 0;
  font-size: 13.2px;
  line-height: 1.5;
  color: inherit;
}
.pf-alert code {
  background: rgba(0, 0, 0, 0.35);
  padding: 2px 6px;
  border-radius: 5px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 12px;
}

/* ── Empty State ─────────────────────────────────────────────────────────── */
.pf-empty {
  text-align: center;
  padding: 56px 28px;
  background: linear-gradient(180deg, #111827 0%, #0d1424 100%);
  border: 1.5px dashed rgba(129, 140, 248, 0.32);
  border-radius: 16px;
  color: #cbd5e1;
}
.pf-empty-icon {
  font-size: 44px;
  margin-bottom: 12px;
}
.pf-empty h3 {
  margin: 0 0 8px 0;
  font-size: 19px;
  font-weight: 800;
  color: #f8fafc;
}
.pf-empty p {
  margin: 0 auto 18px auto;
  max-width: 480px;
  font-size: 13.8px;
  line-height: 1.55;
  color: #94a3b8;
}
.pf-empty-chips {
  display: flex;
  justify-content: center;
  gap: 8px;
  flex-wrap: wrap;
}

/* ── KPI Row ─────────────────────────────────────────────────────────────── */
.pf-kpi-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 10px;
  margin-bottom: 14px;
}
.pf-kpi-card {
  background: #131c2e;
  border: 1px solid rgba(148, 163, 184, 0.16);
  border-radius: 13px;
  padding: 15px 16px;
}
.pf-kpi-num {
  font-size: 23px;
  font-weight: 800;
  color: #f8fafc;
  font-family: 'JetBrains Mono', monospace;
}
.pf-kpi-lbl {
  font-size: 10.5px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #94a3b8;
  margin-top: 3px;
}

/* ── Architecture Step Grid ──────────────────────────────────────────────── */
.pf-step-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
  gap: 10px;
  margin: 12px 0;
}
.pf-step-item {
  background: #131c2e;
  border: 1px solid rgba(148, 163, 184, 0.16);
  border-radius: 12px;
  padding: 14px 16px;
}
.pf-step-tag {
  font-size: 10.5px;
  font-weight: 800;
  color: #818cf8;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}
.pf-step-name {
  font-size: 14px;
  font-weight: 700;
  color: #f8fafc;
  margin: 4px 0;
}
.pf-step-desc {
  font-size: 12.2px;
  color: #94a3b8;
  line-height: 1.5;
}

/* ── Interactive SVG Graph & Analytics Card ──────────────────────────────── */
.pf-chart-card {
  background: #11192b;
  border: 1px solid rgba(129, 140, 248, 0.24);
  border-radius: 15px;
  padding: 16px 18px;
  margin-bottom: 16px;
}

.pf-chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 10px;
}

.pf-chart-title {
  font-size: 12px;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #c7d2fe;
}

.pf-chart-legend {
  font-size: 11px;
  color: #94a3b8;
}

.pf-svg-wrap {
  width: 100%;
  overflow-x: auto;
}

/* ── Expandable Study Materials (<details>) ──────────────────────────────── */
.pf-study-details {
  margin-top: 12px;
  background: rgba(8, 12, 21, 0.55);
  border: 1px solid rgba(148, 163, 184, 0.16);
  border-radius: 10px;
  overflow: hidden;
}

.pf-study-details summary {
  cursor: pointer;
  padding: 9px 13px;
  font-size: 12px;
  font-weight: 700;
  color: #a5b4fc;
  list-style: none;
  display: flex;
  justify-content: space-between;
  align-items: center;
  user-select: none;
}

.pf-study-details summary::-webkit-details-marker { display: none; }
.pf-study-details summary:hover { background: rgba(99, 102, 241, 0.10); }

.pf-study-body {
  padding: 10px 13px 13px 13px;
  border-top: 1px solid rgba(148, 163, 184, 0.12);
}

.pf-practice-box {
  font-size: 12.2px;
  color: #cbd5e1;
  background: rgba(99, 102, 241, 0.10);
  border-left: 3px solid #6366f1;
  padding: 8px 11px;
  border-radius: 6px;
  margin-bottom: 10px;
  line-height: 1.45;
}

.pf-resource-row {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}

.pf-res-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 11.5px;
  font-weight: 600;
  color: #e2e8f0 !important;
  text-decoration: none !important;
  background: #172136;
  border: 1px solid rgba(148, 163, 184, 0.24);
  padding: 5px 10px;
  border-radius: 8px;
  transition: all 0.14s ease;
}

.pf-res-btn:hover {
  background: rgba(99, 102, 241, 0.24);
  border-color: rgba(129, 140, 248, 0.50);
  color: #ffffff !important;
  transform: translateY(-1px);
}

.pf-res-note {
  font-size: 10.5px;
  color: #64748b;
  margin-top: 8px;
}

/* ── Live Progress Bar ───────────────────────────────────────────────────── */
.pf-prog-card {
  background: #11192b;
  border: 1px solid rgba(148, 163, 184, 0.16);
  border-radius: 12px;
  padding: 13px 15px;
  margin-bottom: 10px;
}

.pf-prog-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12.5px;
  font-weight: 700;
  color: #e2e8f0;
  margin-bottom: 8px;
}

.pf-prog-track {
  width: 100%;
  height: 10px;
  border-radius: 999px;
  background: #080c15;
  border: 1px solid rgba(148, 163, 184, 0.18);
  overflow: hidden;
}

.pf-prog-fill {
  height: 100%;
  border-radius: 999px;
  background: linear-gradient(90deg, #6366f1 0%, #22d3ee 55%, #34d399 100%);
  transition: width 0.25s ease;
}
"""


def _esc(value: Any) -> str:
    return html.escape(str(value or ""))


def render_hero_header(llm_status: dict[str, Any] | None = None, cache_backend: str = "", langfuse_status: str = "") -> str:
    return """
    <div class="pf-hero">
      <div class="pf-hero-top">
        <div>
          <div class="pf-brand">
            <div class="pf-logo-badge">PF</div>
            <h1>PathForge AI &mdash; Learning Path Generator</h1>
          </div>
          <p class="pf-hero-sub">
            Turn any skill into a clear, step-by-step learning roadmap with study materials and progress tracking.
          </p>
        </div>
      </div>
    </div>
    """


def render_empty_state() -> str:
    return """
    <div class="pf-empty">
      <div class="pf-empty-icon">&#129517;</div>
      <h3>Ready to map your next skill</h3>
      <p>
        Enter any skill on the left and click <strong style="color:#a5b4fc;">Generate Learning Roadmap</strong>
        to get a clear, stage-by-stage learning plan with study materials.
      </p>
      <div class="pf-empty-chips">
        <span class="pf-badge pf-badge-indigo">Data Science</span>
        <span class="pf-badge pf-badge-sky">Pandas</span>
        <span class="pf-badge pf-badge-emerald">Quantum Error Correction</span>
      </div>
    </div>
    """


def render_telemetry_strip(response: PipelineResponse) -> str:
    t = response.telemetry
    mode_color = {
        "LIVE_GEMINI": "#34d399",
        "DEMO_FALLBACK": "#fbbf24",
        "CACHE_HIT": "#38bdf8",
        "GUARDRAIL_BLOCK": "#fb7185",
    }.get(t.execution_mode, "#e2e8f0")

    cache_color = "#38bdf8" if t.cache_status == "HIT" else "#cbd5e1"
    guard_ok = response.input_guardrail.passed and (
        response.output_guardrail is None or response.output_guardrail.passed
    )
    guard_lbl = "PASS" if guard_ok else "BLOCKED"
    guard_color = "#34d399" if guard_ok else "#fb7185"

    return f"""
    <div class="pf-telemetry-grid">
      <div class="pf-metric-box">
        <div class="pf-metric-label">Execution Mode</div>
        <div class="pf-metric-value" style="color:{mode_color}">{_esc(t.execution_mode)}</div>
        <div class="pf-metric-sub">{_esc(t.model_name)}</div>
      </div>
      <div class="pf-metric-box">
        <div class="pf-metric-label">Route Taken</div>
        <div class="pf-metric-value" style="font-size:12px;color:#c7d2fe">{_esc(t.routing_decision)}</div>
        <div class="pf-metric-sub">via RunnableBranch</div>
      </div>
      <div class="pf-metric-box">
        <div class="pf-metric-label">Cache Status</div>
        <div class="pf-metric-value" style="color:{cache_color}">{_esc(t.cache_status)}</div>
        <div class="pf-metric-sub">{_esc(t.cache_backend)}</div>
      </div>
      <div class="pf-metric-box">
        <div class="pf-metric-label">Latency</div>
        <div class="pf-metric-value">{t.latency_ms:.1f} ms</div>
        <div class="pf-metric-sub">LLM calls: {t.llm_calls} &bull; ~{t.estimated_tokens} tok</div>
      </div>
      <div class="pf-metric-box">
        <div class="pf-metric-label">Guardrails</div>
        <div class="pf-metric-value" style="color:{guard_color}">{guard_lbl}</div>
        <div class="pf-metric-sub">Trace: {_esc(t.trace_id)}</div>
      </div>
    </div>
    """


_STAGE_COLORS = ("#6366f1", "#22d3ee", "#a78bfa", "#34d399", "#fbbf24", "#fb7185")

_OFFICIAL_DOCS: dict[str, tuple[str, str]] = {
    "pandas": ("Pandas Official Docs", "https://pandas.pydata.org/docs/"),
    "python": ("Python Official Tutorial", "https://docs.python.org/3/tutorial/"),
    "numpy": ("NumPy Learn", "https://numpy.org/learn/"),
    "sql": ("SQLite / SQL Guide", "https://www.postgresql.org/docs/current/tutorial.html"),
    "git": ("Pro Git Book", "https://git-scm.com/book/en/v2"),
    "react": ("React Official Docs", "https://react.dev/learn"),
    "pytorch": ("PyTorch Tutorials", "https://pytorch.org/tutorials/"),
    "machine learning": ("Scikit-learn User Guide", "https://scikit-learn.org/stable/user_guide.html"),
    "data science": ("Kaggle Learn Courses", "https://www.kaggle.com/learn"),
    "docker": ("Docker Docs", "https://docs.docker.com/get-started/"),
    "quantum": ("IBM Quantum Learning", "https://learning.quantum.ibm.com/"),
}


def _short_label(text: str, max_len: int = 18) -> str:
    clean = " ".join(str(text or "").split())
    return clean if len(clean) <= max_len else clean[: max_len - 1].rstrip() + "…"


def _render_progression_svg(ticket: Any) -> str:
    """Render an interactive inline SVG graph: connected stage flow + effort bars & week timeline."""
    milestones = ticket.stage_milestones
    if not milestones:
        return ""

    n = len(milestones)
    max_hrs = max(m.estimated_hours for m in milestones)
    total_hrs = sum(m.estimated_hours for m in milestones)
    weekly = max(1, int(ticket.weekly_hours))

    # Layout constants
    svg_w = 780
    svg_h = 250
    pad_l = 42
    pad_r = 30
    inner_w = svg_w - pad_l - pad_r
    gap = inner_w / n

    # ── Top Row: Connected Node Pipeline Flow ──
    node_y = 46
    flow_elems: list[str] = []
    if n > 1:
        flow_elems.append(
            f'<line x1="{pad_l + gap / 2:.1f}" y1="{node_y}" x2="{pad_l + inner_w - gap / 2:.1f}" y2="{node_y}" '
            f'stroke="rgba(129,140,248,0.45)" stroke-width="3" stroke-dasharray="6 5" />'
        )

    cum_hours = 0
    bar_elems: list[str] = []
    line_points: list[str] = []
    bar_base_y = 200
    bar_max_h = 92

    for idx, m in enumerate(milestones):
        cx = pad_l + gap * idx + gap / 2
        color = _STAGE_COLORS[idx % len(_STAGE_COLORS)]
        prev_wk = max(1, int(cum_hours // weekly) + 1)
        cum_hours += m.estimated_hours
        end_wk = max(prev_wk, int((cum_hours + weekly - 1) // weekly))
        wk_lbl = f"Wk {prev_wk}" if prev_wk == end_wk else f"Wk {prev_wk}–{end_wk}"
        tip = _esc(f"Stage {m.order}: {m.stage} | ~{m.estimated_hours} hrs | {len(m.topics)} topics | {wk_lbl}")

        # Connected node
        flow_elems.append(
            f'<g><title>{tip}</title>'
            f'<circle cx="{cx:.1f}" cy="{node_y}" r="18" fill="#0b1120" stroke="{color}" stroke-width="2.6" />'
            f'<text x="{cx:.1f}" y="{node_y + 4}" text-anchor="middle" fill="#f8fafc" '
            f'font-size="11.5" font-weight="700" font-family="JetBrains Mono, monospace">{m.order:02d}</text>'
            f'<text x="{cx:.1f}" y="{node_y + 34}" text-anchor="middle" fill="#cbd5e1" '
            f'font-size="10.5" font-weight="600">{_esc(_short_label(m.stage, 16))}</text>'
            f'</g>'
        )

        # Effort bar
        bar_w = min(64, max(28, gap * 0.46))
        bh = max(14, (m.estimated_hours / max_hrs) * bar_max_h)
        by = bar_base_y - bh
        bx = cx - bar_w / 2
        bar_elems.append(
            f'<g><title>{tip}</title>'
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="7" '
            f'fill="{color}" fill-opacity="0.82" />'
            f'<text x="{cx:.1f}" y="{by - 6:.1f}" text-anchor="middle" fill="#f8fafc" '
            f'font-size="10.5" font-weight="700" font-family="JetBrains Mono, monospace">{m.estimated_hours}h</text>'
            f'<text x="{cx:.1f}" y="{bar_base_y + 16}" text-anchor="middle" fill="#94a3b8" '
            f'font-size="10" font-weight="600">{wk_lbl}</text>'
            f'<text x="{cx:.1f}" y="{bar_base_y + 30}" text-anchor="middle" fill="#64748b" '
            f'font-size="9.5">{len(m.topics)} topics</text>'
            f'</g>'
        )

        # Cumulative progression curve point
        ly = bar_base_y - (cum_hours / max(total_hrs, 1)) * (bar_max_h + 6)
        line_points.append(f"{cx:.1f},{ly:.1f}")

    # Subtle axis baseline
    baseline = (
        f'<line x1="{pad_l - 8}" y1="{bar_base_y}" x2="{svg_w - pad_r + 8}" y2="{bar_base_y}" '
        f'stroke="rgba(148,163,184,0.25)" stroke-width="1" />'
    )
    cum_line = ""
    if len(line_points) > 1:
        cum_line = (
            f'<polyline fill="none" stroke="#38bdf8" stroke-width="2.2" stroke-opacity="0.85" '
            f'points="{" ".join(line_points)}" />'
        )
        for pt in line_points:
            px, py = pt.split(",")
            cum_line += f'<circle cx="{px}" cy="{py}" r="3.5" fill="#080c15" stroke="#38bdf8" stroke-width="2" />'

    return f"""
    <div class="pf-chart-card">
      <div class="pf-chart-header">
        <span class="pf-chart-title">&#128200; Interactive Learning Journey &amp; Effort Graph</span>
        <span class="pf-chart-legend">Bars = Hours/Stage &bull; Blue Line = Cumulative Progress &bull; Total: <strong>{total_hrs} hrs</strong> (~{ticket.estimated_duration_weeks} wks) &bull; Hover bars for details</span>
      </div>
      <div class="pf-svg-wrap">
        <svg viewBox="0 0 {svg_w} {svg_h}" width="100%" role="img" aria-label="Learning Roadmap Graph" style="display:block;min-width:520px;">
          {''.join(flow_elems)}
          {baseline}
          {''.join(bar_elems)}
          {cum_line}
        </svg>
      </div>
    </div>
    """


def _build_stage_resources_html(skill: str, scope: str, stage_name: str, topics: list[str]) -> str:
    """Build honest, always-working curated search links + mini-project idea per stage."""
    focus_topic = topics[0] if topics else stage_name
    query = urllib.parse.quote_plus(f"{skill} {focus_topic} tutorial")
    yt_url = f"https://www.youtube.com/results?search_query={query}"
    wiki_q = urllib.parse.quote_plus(focus_topic)
    wiki_url = f"https://en.wikipedia.org/w/index.php?search={wiki_q}"
    gh_q = urllib.parse.quote_plus(f"{skill} {stage_name}")
    gh_url = f"https://github.com/search?q={gh_q}&type=repositories"
    extra_btn = ""

    if scope == "advanced":
        arxiv_q = urllib.parse.quote_plus(f"{skill} {focus_topic}")
        extra_btn = f'<a class="pf-res-btn" href="https://arxiv.org/search/?query={arxiv_q}&searchtype=all" target="_blank" rel="noopener">&#128300; Research Papers (arXiv)</a>'
    else:
        google_q = urllib.parse.quote_plus(f"{skill} {focus_topic} practice exercises")
        extra_btn = f'<a class="pf-res-btn" href="https://www.google.com/search?q={google_q}" target="_blank" rel="noopener">&#128221; Practice Exercises</a>'

    # Check if skill matches a canonical official documentation site
    official_btn = ""
    lower_skill = skill.lower()
    for key, (lbl, url) in _OFFICIAL_DOCS.items():
        if key in lower_skill:
            official_btn = f'<a class="pf-res-btn" href="{url}" target="_blank" rel="noopener">&#128216; {_esc(lbl)}</a>'
            break

    joined = ", ".join(topics[:2]) if topics else stage_name
    practice_idea = (
        f"Build a short hands-on exercise or study notebook applying <strong>{_esc(joined)}</strong> "
        f"to a realistic <strong>{_esc(skill)}</strong> example, and summarize 3 key takeaways in your own words."
    )

    return f"""
    <details class="pf-study-details">
      <summary>
        <span>&#128214; Study Materials &amp; Practice Idea</span>
        <span style="font-size:11px;color:#64748b;">Expand &#9662;</span>
      </summary>
      <div class="pf-study-body">
        <div class="pf-practice-box"><strong>&#128736; Mini-Project / Practice:</strong> {practice_idea}</div>
        <div class="pf-resource-row">
          {official_btn}
          <a class="pf-res-btn" href="{yt_url}" target="_blank" rel="noopener">&#9654; Video Lectures (YouTube)</a>
          <a class="pf-res-btn" href="{wiki_url}" target="_blank" rel="noopener">&#128196; Concept Guide (Wikipedia)</a>
          <a class="pf-res-btn" href="{gh_url}" target="_blank" rel="noopener">&#128187; Example Projects (GitHub)</a>
          {extra_btn}
        </div>
        <div class="pf-res-note">Links open live curated searches &amp; official documentation so they never break.</div>
      </div>
    </details>
    """


def render_progress_bar(completed_count: int, total_count: int, total_hours: int) -> str:
    """Render live interactive completion bar driven by Gradio CheckboxGroup."""
    if total_count <= 0:
        return ""
    pct = round((completed_count / total_count) * 100)
    rem_hrs = max(0, round(total_hours * (1 - completed_count / total_count)))
    return f"""
    <div class="pf-prog-card">
      <div class="pf-prog-top">
        <span>&#127919; Study Progress: <strong style="color:#a5b4fc;">{completed_count} / {total_count}</strong> topics completed</span>
        <span style="color:#34d399;font-family:'JetBrains Mono',monospace;">{pct}% &bull; ~{rem_hrs}h left</span>
      </div>
      <div class="pf-prog-track">
        <div class="pf-prog-fill" style="width:{pct}%;"></div>
      </div>
    </div>
    """


def render_roadmap_html(response: PipelineResponse) -> str:
    telemetry = ""

    if not response.ok or response.telemetry.routing_decision == "blocked_by_guardrail":
        rules = ", ".join(
            response.input_guardrail.triggered_rules
            or (response.output_guardrail.triggered_rules if response.output_guardrail else [])
        )
        return (
            telemetry
            + f"""
        <div class="pf-alert pf-alert-danger">
          <h3>&#128737; Blocked by Safety &amp; Scope Guardrail</h3>
          <p>{_esc(response.error or response.input_guardrail.details)}</p>
          <p style="margin-top:8px;font-size:12px;">
            <strong>Verdict:</strong> <code>{_esc(response.input_guardrail.verdict)}</code> &nbsp;|&nbsp;
            <strong>Triggered Rules:</strong> <code>{_esc(rules or 'policy_check')}</code>
          </p>
        </div>
        """
        )

    if response.roadmap is None or response.ticket is None:
        msg = (
            response.ticket.clarification_message
            if response.ticket and response.ticket.clarification_message
            else "Please enter a more specific skill or domain."
        )
        return (
            telemetry
            + f"""
        <div class="pf-alert pf-alert-warn">
          <h3>&#128161; Clarification Needed Before Building Roadmap</h3>
          <p>{_esc(msg)}</p>
          <div style="margin-top:11px;display:flex;gap:8px;flex-wrap:wrap;">
            <span class="pf-badge pf-badge-indigo">Try: Data Science</span>
            <span class="pf-badge pf-badge-sky">Try: Pandas</span>
            <span class="pf-badge pf-badge-emerald">Try: Quantum Error Correction</span>
          </div>
        </div>
        """
        )

    rm = response.roadmap
    ticket = response.ticket
    analysis = response.analysis
    scope_badge_cls = {
        "broad": "pf-badge-indigo",
        "narrow": "pf-badge-sky",
        "advanced": "pf-badge-emerald",
    }.get(ticket.scope, "pf-badge-slate")

    notice_html = ""
    if response.telemetry.execution_mode == "DEMO_FALLBACK":
        fb_msg = response.metadata.get("fallback_notice") or (
            "Running in local Demo Fallback mode. Uncheck 'Demo Fallback Mode' on the left to use Live Gemini."
        )
        notice_html = f"""
        <div class="pf-alert pf-alert-info" style="padding:10px 14px;">
          <p style="font-size:12.3px;"><strong>&#9432; Mode Notice:</strong> {_esc(fb_msg)}</p>
        </div>
        """

    warning_html = ""
    all_warnings = list(response.input_guardrail.warnings) + (
        list(response.output_guardrail.warnings) if response.output_guardrail else []
    )
    if all_warnings:
        warning_html = f"""
        <div class="pf-alert pf-alert-warn" style="padding:9px 14px;">
          <p style="font-size:12px;"><strong>Guardrail Warnings:</strong> {_esc(', '.join(all_warnings))}</p>
        </div>
        """

    prereqs_html = ""
    if ticket.prerequisites:
        chips = "".join(f'<span class="pf-prereq-chip">{_esc(p)}</span>' for p in ticket.prerequisites)
        prereqs_html = f"""
        <div style="margin-top:12px;">
          <span style="font-size:10.5px;font-weight:700;text-transform:uppercase;color:#94a3b8;letter-spacing:0.06em;">
            Recommended Prerequisites
          </span>
          <div class="pf-prereq-strip">{chips}</div>
        </div>
        """

    summary_html = f"""
    <div class="pf-summary-banner">
      <div class="pf-summary-heading">
        <span>{_esc(response.normalized_skill)}</span>
        <span class="pf-badge {scope_badge_cls}">{_esc(ticket.scope.upper())} SCOPE</span>
        <span class="pf-badge pf-badge-slate">{len(rm.learning_stages)} Stages &bull; {len(rm.key_topics)} Topics</span>
        <span class="pf-badge pf-badge-emerald">~{ticket.estimated_duration_weeks} Wks ({ticket.weekly_hours}h/wk)</span>
      </div>
      <p class="pf-summary-text">{_esc(rm.learning_goal_summary)}</p>
      {prereqs_html}
    </div>
    """

    stage_cards = []
    for m in ticket.stage_milestones:
        alt_cls = f"pf-stage-alt-{(m.order - 1) % 5}"
        topic_chips = "".join(f'<span class="pf-topic-chip">{_esc(t)}</span>' for t in m.topics)
        if not topic_chips:
            topic_chips = '<span class="pf-topic-chip">Consolidation &amp; Review</span>'
        resources_html = _build_stage_resources_html(
            skill=response.normalized_skill,
            scope=ticket.scope,
            stage_name=m.stage,
            topics=m.topics,
        )
        stage_cards.append(
            f"""
            <div class="pf-stage-card {alt_cls}">
              <div class="pf-stage-num">{m.order:02d}</div>
              <div>
                <div class="pf-stage-header">
                  <div class="pf-stage-title">{_esc(m.stage)}</div>
                  <div class="pf-stage-meta">~{m.estimated_hours} hrs</div>
                </div>
                <div class="pf-stage-obj">{_esc(m.objective)}</div>
                <div class="pf-topic-list">{topic_chips}</div>
                {resources_html}
              </div>
            </div>
            """
        )

    graph_html = _render_progression_svg(ticket)

    confidence_txt = f"{analysis.scope_analysis.confidence:.0%}" if analysis else "-"
    domain_txt = analysis.domain_analysis.domain if analysis else ticket.domain
    subdomain_txt = analysis.domain_analysis.subdomain if analysis else "-"

    ticket_html = f"""
    <div class="pf-card">
      <div class="pf-card-title">
        <span>Learning Plan Summary</span>
        <span class="pf-badge pf-badge-indigo">{_esc(ticket.roadmap_id)}</span>
      </div>
      <div class="pf-ticket-grid">
        <div class="pf-ticket-kv"><div class="pf-ticket-k">Priority Depth</div><div class="pf-ticket-v">{_esc(ticket.priority_depth)}</div></div>
        <div class="pf-ticket-kv"><div class="pf-ticket-k">Assigned Track</div><div class="pf-ticket-v">{_esc(ticket.assigned_track)}</div></div>
        <div class="pf-ticket-kv"><div class="pf-ticket-k">Domain / Subdomain</div><div class="pf-ticket-v">{_esc(domain_txt)} / {_esc(subdomain_txt)}</div></div>
        <div class="pf-ticket-kv"><div class="pf-ticket-k">Scope Confidence</div><div class="pf-ticket-v">{confidence_txt}</div></div>
        <div class="pf-ticket-kv"><div class="pf-ticket-k">Human Review</div><div class="pf-ticket-v">{'Yes — Recommended' if ticket.human_review_required else 'No — Auto Approved'}</div></div>
        <div class="pf-ticket-kv"><div class="pf-ticket-k">Estimated Pace</div><div class="pf-ticket-v">{ticket.estimated_duration_weeks} wks @ {ticket.weekly_hours} hrs/wk</div></div>
      </div>
    </div>
    """

    return f"{telemetry}{notice_html}{warning_html}{summary_html}{graph_html}<div class='pf-timeline'>{''.join(stage_cards)}</div>{ticket_html}"


def render_eval_kpis(summary: dict[str, Any]) -> str:
    return f"""
    <div class="pf-kpi-row">
      <div class="pf-kpi-card">
        <div class="pf-kpi-num" style="color:#34d399">{summary['overall_pass_rate_pct']}%</div>
        <div class="pf-kpi-lbl">Overall Pass Rate ({summary['passed_cases']}/{summary['total_cases']})</div>
      </div>
      <div class="pf-kpi-card">
        <div class="pf-kpi-num" style="color:#818cf8">{summary['guardrail_accuracy_pct']}%</div>
        <div class="pf-kpi-lbl">Guardrail Accuracy</div>
      </div>
      <div class="pf-kpi-card">
        <div class="pf-kpi-num" style="color:#38bdf8">{summary['routing_accuracy_pct']}%</div>
        <div class="pf-kpi-lbl">Routing Accuracy</div>
      </div>
      <div class="pf-kpi-card">
        <div class="pf-kpi-num" style="color:#f8fafc">{summary['schema_validity_pct']}%</div>
        <div class="pf-kpi-lbl">Schema Validity</div>
      </div>
      <div class="pf-kpi-card">
        <div class="pf-kpi-num" style="color:#c084fc">{summary['avg_topic_grounding_pct']}%</div>
        <div class="pf-kpi-lbl">Avg Topic Grounding</div>
      </div>
      <div class="pf-kpi-card">
        <div class="pf-kpi-num" style="color:#fbbf24">{summary['avg_latency_ms']} ms</div>
        <div class="pf-kpi-lbl">Avg Latency</div>
      </div>
    </div>
    """


def render_guardrail_diag(report: GuardrailReport) -> str:
    cls = "pf-alert-info" if report.passed else "pf-alert-danger"
    status = "PASSED &#10003;" if report.passed else "BLOCKED &#10007;"
    rules = ", ".join(report.triggered_rules) if report.triggered_rules else "None"
    warns = ", ".join(report.warnings) if report.warnings else "None"
    return f"""
    <div class="pf-alert {cls}">
      <h3>{_esc(report.stage.upper())} Guardrail: {status} &nbsp;<span class="pf-badge pf-badge-slate">{_esc(report.verdict)}</span></h3>
      <p>{_esc(report.details)}</p>
      <p style="margin-top:8px;font-size:12px;">
        <strong>Triggered Rules:</strong> <code>{_esc(rules)}</code> &nbsp;|&nbsp;
        <strong>Warnings:</strong> <code>{_esc(warns)}</code>
      </p>
    </div>
    """


def render_architecture_steps() -> str:
    steps = [
        ("Step 1", "Problem Understanding", "Learners know their goal skill but lack staged structure. Maps skill to stages, topics & goal summary."),
        ("Step 2", "Dependencies", "LangChain, langchain-google-genai, Grandalf, Pydantic v2, Gradio 5, Langfuse, Redis, python-dotenv."),
        ("Step 3", "LLM Configuration", "Google Gemini initialized securely via init_chat_model() with .env loading & transparent demo fallback."),
        ("Step 4", "Prompts & Parsers", "ChatPromptTemplate with System/Human roles + PydanticOutputParser, CommaSeparatedListOutputParser, StrOutputParser."),
        ("Step 5", "4 Analysis Chains", "Independent LCEL chains: Scope, Domain, Safety/Relevance, and Prerequisites."),
        ("Step 6", "Parallel Execution", "RunnableParallel + RunnablePassthrough run all 4 analysis chains simultaneously."),
        ("Step 7", "4 Generation Chains", "Specialized chains: Broad, Narrow, Advanced, and Clarification fallback."),
        ("Step 8", "Conditional Routing", "RunnableBranch dynamically selects the optimal generation chain or rejects invalid input."),
        ("Step 9", "Plan Action Ticket", "Converts roadmap + analysis into track assignment, milestones, pace & human-review flags."),
        ("Step 10", "E2E Integration", "Single runnable pipeline connecting guardrails, cache, analysis, routing, ticket & tracing."),
        ("Step 11", "Evaluation & Lab", "18 synthetic cases covering broad, narrow, advanced, Hinglish, spam, injection, unsafe & gibberish."),
        ("Prod Layer", "Gradio + Redis + Langfuse", "High-contrast 5-tab UI, Redis Cloud TTL cache, Langfuse v3 spans & strict I/O guardrails."),
    ]
    cards = "".join(
        f"""
        <div class="pf-step-item">
          <div class="pf-step-tag">{tag}</div>
          <div class="pf-step-name">{name}</div>
          <div class="pf-step-desc">{desc}</div>
        </div>
        """
        for tag, name, desc in steps
    )
    return f"<div class='pf-step-grid'>{cards}</div>"


def roadmap_to_markdown(response: PipelineResponse) -> str:
    """Export a generated roadmap cleanly as a downloadable Markdown study plan."""
    if not response.roadmap or not response.ticket:
        return f"# PathForge AI Result\n\nInput: `{response.skill_input}`\n\nStatus: {response.error or 'Clarification required'}\n"
    rm = response.roadmap
    t = response.ticket
    lines = [
        f"# Learning Roadmap: {response.normalized_skill}",
        "",
        f"> **Roadmap ID:** `{t.roadmap_id}` | **Scope:** `{t.scope.upper()}` | **Track:** {t.assigned_track} | **Est. Duration:** ~{t.estimated_duration_weeks} weeks ({t.weekly_hours} hrs/week)",
        "",
        "## Learning Goal Summary",
        rm.learning_goal_summary,
        "",
    ]
    if t.prerequisites:
        lines += ["## Recommended Prerequisites", *[f"- {p}" for p in t.prerequisites], ""]
    lines += ["## Stage-by-Stage Plan", ""]
    for m in t.stage_milestones:
        lines.append(f"### Stage {m.order}: {m.stage} (~{m.estimated_hours} hrs)")
        lines.append(f"*{m.objective}*")
        for topic in m.topics:
            lines.append(f"- [ ] {topic}")
        lines.append("")
    lines += [
        "## Exact Problem-Statement JSON Schema",
        "```json",
        rm.model_dump_json(indent=2),
        "```",
    ]
    return "\n".join(lines) + "\n"
