# RBQM Signal Detection Agent — CO45042 Krascendo2

## Purpose

This workspace is an AI agent for **Risk-Based Quality Management (RBQM)** in clinical trials.

The agent reads synthetic clinical trial data from the CO45042 Krascendo2 study (lung cancer, UK sites), builds a statistical baseline from the clean dataset, then detects injected signals in three scenario datasets:

- **Scenario A** — Safety/Tolerability stress (hepatic signals, AE severity, dose interruptions)
- **Scenario B** — Operational pressure (slow sites, low SDV%, query backlog)
- **Scenario C** — Efficacy signal (high ORR on experimental arm, delayed progression)

The agent writes structured JSON findings files. A Streamlit dashboard reads those findings and renders them with charts and a PDF export.

---

## Folder Structure

```
RBQM_AGENT/
├── CLAUDE.md                        ← You are here. Always read this first.
├── data/                            ← Source Excel files (4 files, 13 sheets each)
├── context/                         ← Task-specific context (read only what you need)
│   ├── analysis_guide.md            ← How to analyze data, thresholds, JSON schema
│   ├── safety_context.md            ← Safety signal detection rules
│   ├── ops_context.md               ← Operational metrics rules
│   └── efficacy_context.md          ← Efficacy analysis rules
├── findings/                        ← Your output goes here (JSON files)
├── dashboard/                       ← Streamlit app (reads findings/)
│   ├── app.py
│   └── requirements.txt
└── skills/                          ← Reusable analysis skills
    ├── rbqm_signal_detection.md
    └── rbqm_reporting.md
```

---

## Routing Table

**This is the most important section. For each task, read ONLY the listed files.**

| Task | Read these | Skip these | Use these skills |
|------|-----------|------------|-----------------|
| Profile baseline | `context/analysis_guide.md` | `efficacy_context.md` | `rbqm_signal_detection` |
| Detect safety signals | `context/safety_context.md`, `findings/base_profile.json` | `ops_context.md`, `efficacy_context.md` | `rbqm_signal_detection` |
| Detect operational signals | `context/ops_context.md`, `findings/base_profile.json` | `safety_context.md`, `efficacy_context.md` | `rbqm_signal_detection` |
| Detect efficacy signals | `context/efficacy_context.md`, `findings/base_profile.json` | `safety_context.md`, `ops_context.md` | `rbqm_signal_detection` |
| Detect all signals (full run) | All `context/*.md`, `findings/base_profile.json` | Nothing | Both skills |
| Generate report summary | `findings/*.json` | `data/`, `context/` | `rbqm_reporting` |

**Rule:** Always read `findings/base_profile.json` before analyzing any scenario. If it does not exist, profile the baseline first.

---

## Data Files

| File | Description |
|------|-------------|
| `data/co45042_uk_enhanced_base.xlsx` | Clean synthetic baseline dataset |
| `data/co45042_uk_scenario_A1_safety.xlsx` | Safety/Tolerability stress scenario |
| `data/co45042_uk_scenario_B1_ops.xlsx` | Operational pressure scenario |
| `data/co45042_uk_scenario_C1_efficacy.xlsx` | Efficacy signal scenario |

Each file has 13 sheets: `subjects`, `sites`, `visits`, `labs`, `adverse_events`, `queries`, `monitoring_reports`, `protocol_deviations`, `site_quality_metrics`, `tumor_assessments`, `ECG`, `EX`, `README`

---

## Naming Conventions

| Output | Filename |
|--------|---------|
| Baseline statistical profile | `findings/base_profile.json` |
| Scenario A findings | `findings/scenario_a_findings.json` |
| Scenario B findings | `findings/scenario_b_findings.json` |
| Scenario C findings | `findings/scenario_c_findings.json` |

---

## How to Start

- **"Profile the baseline"** → Read `context/analysis_guide.md` → Analyze `data/co45042_uk_enhanced_base.xlsx` → Write `findings/base_profile.json`
- **"Detect safety signals in Scenario A"** → Read `context/safety_context.md` + `findings/base_profile.json` → Analyze `data/co45042_uk_scenario_A1_safety.xlsx` → Write `findings/scenario_a_findings.json`
- **"Run full analysis"** → Profile baseline if needed → Detect all 3 signal types across all 3 scenarios → Write all findings files
- **"Show me the findings"** → Streamlit dashboard: `cd dashboard && streamlit run app.py`
