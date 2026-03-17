# RBQM Signal Detection Agent — Design Spec

**Date:** 2026-03-17
**Status:** Approved
**Project:** CO45042 Krascendo2 — CRO AI Agent Prototype

---

## Problem

CROs managing clinical trials need to detect safety, operational, and efficacy signals across large multi-site datasets. Current approaches require manual analysis by statisticians and data managers — slow, expensive, and inconsistent.

This prototype demonstrates that a Claude Code agent using a folder-as-workspace architecture can:
1. Build a statistical baseline from a clean trial dataset
2. Automatically detect injected signals in variant scenario datasets
3. Render findings in a shareable dashboard with PDF export

---

## Architecture

### Three-Layer Design (folder-as-workspace)

```
Layer 1 — CLAUDE.md:     Router. Loads first. Contains routing table.
Layer 2 — context/:      Task-specific context files (loaded on demand).
Layer 3 — skills/:       Reusable detection and reporting skills.
```

The agent is Claude Code itself — no Python framework, no separate agent runner.

### Data Flow

```
data/*.xlsx
    ↓ Claude Code reads
context/analysis_guide.md + context/{domain}_context.md
    ↓ guides analysis
skills/rbqm_signal_detection.md
    ↓ detection process
findings/base_profile.json
findings/scenario_{a|b|c}_findings.json
    ↓ Streamlit reads
dashboard/app.py → browser UI + PDF download
```

---

## Datasets

| File | Description |
|------|-------------|
| `co45042_uk_enhanced_base.xlsx` | Clean baseline — 80 subjects, 11 UK sites, 13 sheets |
| `co45042_uk_scenario_A1_safety.xlsx` | Hepatic signals, AE severity stress, dose interruptions |
| `co45042_uk_scenario_B1_ops.xlsx` | Slow sites (UK001/UK006/UK010), SDV% drop, query backlog |
| `co45042_uk_scenario_C1_efficacy.xlsx` | High ORR on EXP arm, delayed PD, durable responses |

---

## Signal Detection Scope

### Safety (Scenario A)
- ALT elevation in experimental arm cycles 1-4
- AE severity distribution shift (Mild/Moderate/Severe)
- Serious adverse event (SAE) count increase
- Divarasib dose interruptions/holds
- QTcF prolongation (>450 ms, >500 ms)

### Operational (Scenario B)
- Per-site SDV% vs target
- Data entry lag by site
- Query rate and open query backlog
- Missed assessments and visit window violations
- RBM risk score changes

### Efficacy (Scenario C)
- Objective Response Rate (ORR) by arm
- Progressive Disease (PD) rate by arm
- Response distribution by assessment week (6/12/18/24 weeks)
- Discontinuation patterns (progression-related)

---

## Anomaly Thresholds

| Severity | Rule |
|----------|------|
| Medium | >20% change from baseline |
| High | >40% change from baseline |
| Critical | >60% change, OR clinical threshold crossed |

**Clinical Critical triggers:** ALT >120 U/L, QTcF >500 ms, any myocarditis, SAE increase >50%.

---

## Findings JSON Schema

```json
{
  "scenario": "A",
  "scenario_name": "Safety / Tolerability Stress",
  "generated_at": "YYYY-MM-DD",
  "summary": { "critical": 0, "high": 0, "medium": 0, "total": 0 },
  "findings": [{
    "id": "safety_001",
    "domain": "safety",
    "signal": "ALT Elevation — Experimental Arm",
    "severity": "High",
    "affected_subjects": [...],
    "affected_sites": [...],
    "metric_label": "Mean ALT (U/L) — EXP Arm, Cycles 1-4",
    "metric_baseline": 28.4,
    "metric_scenario": 52.1,
    "pct_change": 83.5,
    "explanation": "..."
  }]
}
```

---

## Dashboard

**Tech:** Streamlit + Plotly + ReportLab

**Components:**
- Scenario selector (A / B / C)
- Summary badges (Critical / High / Medium counts)
- Tabs: Safety | Operational | Efficacy
- Findings cards with severity badge, metric comparison, explanation
- Charts: ALT bar, AE severity stacked bar, SDV% per site, ORR by arm
- PDF export button (3-page report)

**Run:** `cd dashboard && streamlit run app.py`

---

## Verification

1. Ask Claude Code "Profile the baseline" → `findings/base_profile.json` is written
2. Ask "Detect safety signals in Scenario A" → `findings/scenario_a_findings.json` includes ALT elevation (High) and dose interruption findings
3. Ask "Detect operational signals in Scenario B" → findings flag UK001/UK006/UK010 explicitly
4. Ask "Detect efficacy signals in Scenario C" → ORR uplift finding on EXP arm
5. `streamlit run dashboard/app.py` → all scenarios load, charts render, PDF downloads
6. Demo walkthrough in <5 minutes for CRO audience
