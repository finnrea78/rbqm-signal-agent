# Analysis Guide — RBQM CO45042

## What You Are Doing

You are performing **Risk-Based Quality Management (RBQM)** analysis on synthetic clinical trial data. Your job is to:

1. Build a statistical baseline from the clean dataset
2. Compare each scenario dataset against that baseline
3. Flag anomalies as findings with severity levels
4. Write structured JSON output to `findings/`

---

## Reading the Excel Files

Each workbook has 13 sheets. Use Python with `pandas` and `openpyxl` to read them:

```python
import pandas as pd

sheets = pd.read_excel("data/co45042_uk_enhanced_base.xlsx", sheet_name=None)
subjects = sheets["subjects"]
labs = sheets["labs"]
adverse_events = sheets["adverse_events"]
# etc.
```

**Key sheets per domain:**

| Domain | Primary sheets | Secondary sheets |
|--------|---------------|-----------------|
| Safety | `labs`, `adverse_events`, `EX` | `visits`, `ECG` |
| Operational | `site_quality_metrics`, `monitoring_reports`, `queries` | `protocol_deviations` |
| Efficacy | `tumor_assessments`, `subjects` | `visits` |

---

## Statistical Approach

### Continuous variables
Compute **mean ± SD** and **min/max** per group (experimental arm vs control arm where relevant).

For the baseline profile, capture:
- Mean, SD, median, 5th/95th percentile
- Split by treatment arm where clinically meaningful

### Categorical variables
Compute **frequency counts and percentages** (e.g. AE severity: Mild/Moderate/Severe counts and % of total).

### Comparison to baseline
For each scenario metric, compute:
```
pct_change = ((scenario_value - baseline_value) / baseline_value) * 100
```

---

## Anomaly Thresholds

| Severity | Trigger |
|----------|---------|
| **Medium** | >20% change from baseline |
| **High** | >40% change from baseline |
| **Critical** | >60% change from baseline, OR a clinically defined threshold is crossed |

**Clinical thresholds that always trigger Critical regardless of % change:**
- ALT > 3× ULN (>120 U/L) in any subject
- QTcF > 500 ms in any subject
- Any myocarditis AE (immune-related, life-threatening)
- SAE count increase >50% vs baseline

---

## base_profile.json Schema

Write the baseline profile to `findings/base_profile.json` with this structure:

```json
{
  "generated_at": "YYYY-MM-DD",
  "source_file": "data/co45042_uk_enhanced_base.xlsx",
  "subjects": {
    "total": 80,
    "exp_arm": 42,
    "ctl_arm": 38
  },
  "safety": {
    "mean_alt_exp": 0.0,
    "sd_alt_exp": 0.0,
    "mean_alt_ctl": 0.0,
    "mean_ast_exp": 0.0,
    "ae_severity_dist": { "Mild": 0, "Moderate": 0, "Severe": 0 },
    "sae_count": 0,
    "dose_interruptions": 0,
    "mean_qtcf_ms": 0.0,
    "abnormal_ecg_count": 0
  },
  "ops": {
    "aggregate": {
      "mean_sdv_pct": 0.0,
      "mean_entry_days": 0.0,
      "mean_query_rate": 0.0,
      "total_open_queries": 0
    },
    "per_site": {
      "UK001": {
        "sdv_pct": 0.0,
        "entry_days": 0.0,
        "query_rate": 0.0,
        "open_queries": 0
      }
    }
  },
  "efficacy": {
    "exp_arm": { "CR": 0, "PR": 0, "SD": 0, "PD": 0, "total": 0, "ORR_pct": 0.0 },
    "ctl_arm": { "CR": 0, "PR": 0, "SD": 0, "PD": 0, "total": 0, "ORR_pct": 0.0 }
  }
}
```

---

## Scenario Findings Schema

Write each scenario to `findings/scenario_{a|b|c}_findings.json`:

```json
{
  "scenario": "A",
  "scenario_name": "Safety / Tolerability Stress",
  "source_file": "data/co45042_uk_scenario_A1_safety.xlsx",
  "generated_at": "YYYY-MM-DD",
  "summary": {
    "critical": 0,
    "high": 0,
    "medium": 0,
    "total": 0
  },
  "findings": [
    {
      "id": "safety_001",
      "domain": "safety",
      "signal": "ALT Elevation — Experimental Arm",
      "severity": "High",
      "affected_subjects": ["UK003-001", "UK007-002"],
      "affected_sites": ["UK003", "UK007"],
      "metric_label": "Mean ALT (U/L) — Experimental Arm, Cycles 1-4",
      "metric_baseline": 28.4,
      "metric_scenario": 52.1,
      "pct_change": 83.5,
      "explanation": "Mean ALT in cycles 1-4 of the experimental arm is 83% above baseline. 12 of 42 experimental subjects showed ALT >80 U/L at least once, consistent with hepatic toxicity from Divarasib. Protocol dose reduction criteria triggered at ALT >80 U/L."
    }
  ]
}
```

**Rules for writing findings:**
- Each finding must have a unique `id` within its file (domain prefix + 3-digit number)
- `explanation` must be plain English, 1-3 sentences, suitable for a CRO medical monitor
- `affected_subjects` and `affected_sites` should be the actual IDs from the data
- If a metric has no meaningful baseline comparator (e.g. a new signal type), set `metric_baseline` to `null` and explain in `explanation`
- Always populate `summary` counts after writing all findings
