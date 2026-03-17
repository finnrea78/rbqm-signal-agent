# Skill: RBQM Signal Detection

## Purpose

This skill defines the step-by-step process for detecting anomalies in clinical trial datasets by comparing a scenario to the baseline profile.

---

## Step 1: Load and Validate Data

```python
import pandas as pd
import json
from datetime import date

def load_workbook(filepath):
    """Load all sheets from an Excel workbook."""
    return pd.read_excel(filepath, sheet_name=None)

def load_base_profile(findings_dir="findings/"):
    """Load the baseline statistical profile."""
    with open(f"{findings_dir}base_profile.json") as f:
        return json.load(f)
```

Validate that expected sheets exist. If a sheet is missing, note it in findings but continue.

---

## Step 2: Compute Baseline Statistics

When profiling the baseline (`profile baseline` task):

```python
def compute_safety_baseline(sheets):
    labs = sheets["labs"]
    subjects = sheets["subjects"]
    ae = sheets["adverse_events"]
    ex = sheets["EX"]
    ecg = sheets["ECG"]

    # Join labs to subjects for arm assignment
    labs_merged = labs.merge(subjects[["subject_id", "arm"]], on="subject_id")
    exp_labs = labs_merged[labs_merged["arm"] == "Divarasib+Pembrolizumab"]

    return {
        "mean_alt_exp": exp_labs["ALT_U_L"].mean(),
        "sd_alt_exp": exp_labs["ALT_U_L"].std(),
        "mean_alt_ctl": labs_merged[labs_merged["arm"] != "Divarasib+Pembrolizumab"]["ALT_U_L"].mean(),
        "mean_ast_exp": exp_labs["AST_U_L"].mean(),
        "ae_severity_dist": ae["severity"].value_counts().to_dict(),
        "sae_count": int(ae["serious"].sum()),
        "dose_interruptions": int(len(ex[(ex["drug"] == "Divarasib") & (ex["status"] != "Given")])),
        "mean_qtcf_ms": ecg["qtcF_ms"].mean(),
        "abnormal_ecg_count": int(ecg["abnormal"].sum())
    }

def compute_ops_baseline(sheets):
    sqm = sheets["site_quality_metrics"]
    per_site = {}
    for _, row in sqm.iterrows():
        per_site[row["site_id"]] = {
            "sdv_pct": row["median_sdv_percent"],
            "entry_days": row["median_data_entry_days"],
            "query_rate": row["query_rate_per_visit"],
            "open_queries": int(row["open_queries"]),
            "rbm_risk_score": row["rbm_risk_score_0_100"]
        }
    return {
        "aggregate": {
            "mean_sdv_pct": sqm["median_sdv_percent"].mean(),
            "mean_entry_days": sqm["median_data_entry_days"].mean(),
            "mean_query_rate": sqm["query_rate_per_visit"].mean(),
            "total_open_queries": int(sqm["open_queries"].sum())
        },
        "per_site": per_site
    }

def compute_efficacy_baseline(sheets):
    ta = sheets["tumor_assessments"]
    subjects = sheets["subjects"]
    merged = ta.merge(subjects[["subject_id", "arm"]], on="subject_id")

    def best_response(group):
        priority = {"CR": 4, "PR": 3, "SD": 2, "PD": 1}
        return max(group["response_recist"].tolist(), key=lambda r: priority.get(r, 0))

    bor = merged.groupby("subject_id").apply(
        lambda g: pd.Series({"arm": g["arm"].iloc[0], "bor": best_response(g)})
    ).reset_index()

    def arm_stats(arm_label):
        arm_data = bor[bor["arm"] == arm_label]
        total = len(arm_data)
        counts = arm_data["bor"].value_counts().to_dict()
        cr = counts.get("CR", 0)
        pr = counts.get("PR", 0)
        return {
            "CR": cr, "PR": pr,
            "SD": counts.get("SD", 0),
            "PD": counts.get("PD", 0),
            "total": total,
            "ORR_pct": round((cr + pr) / total * 100, 1) if total > 0 else 0
        }

    return {
        "exp_arm": arm_stats("Divarasib+Pembrolizumab"),
        "ctl_arm": arm_stats("Pembrolizumab+Chemo")
    }
```

---

## Step 3: Detect Anomalies

### Severity Assignment

```python
def get_severity(pct_change, critical_threshold=None):
    """
    Assign severity based on % change from baseline.
    Optional clinical critical_threshold bypasses % rules.
    """
    abs_change = abs(pct_change)
    if critical_threshold is not None:
        return "Critical"
    if abs_change >= 60:
        return "Critical"
    elif abs_change >= 40:
        return "High"
    elif abs_change >= 20:
        return "Medium"
    return None  # No finding
```

### Finding Construction

```python
def make_finding(id_, domain, signal, severity, baseline_val, scenario_val,
                  affected_subjects=None, affected_sites=None, explanation=""):
    pct = ((scenario_val - baseline_val) / baseline_val * 100) if baseline_val else None
    return {
        "id": id_,
        "domain": domain,
        "signal": signal,
        "severity": severity,
        "affected_subjects": affected_subjects or [],
        "affected_sites": affected_sites or [],
        "metric_baseline": round(baseline_val, 2) if baseline_val is not None else None,
        "metric_scenario": round(scenario_val, 2) if scenario_val is not None else None,
        "pct_change": round(pct, 1) if pct is not None else None,
        "explanation": explanation
    }
```

---

## Step 4: Write Findings File

```python
def write_findings(scenario_letter, scenario_name, source_file, findings_list,
                   findings_dir="findings/"):
    critical = sum(1 for f in findings_list if f["severity"] == "Critical")
    high = sum(1 for f in findings_list if f["severity"] == "High")
    medium = sum(1 for f in findings_list if f["severity"] == "Medium")

    output = {
        "scenario": scenario_letter.upper(),
        "scenario_name": scenario_name,
        "source_file": source_file,
        "generated_at": str(date.today()),
        "summary": {
            "critical": critical, "high": high,
            "medium": medium, "total": len(findings_list)
        },
        "findings": findings_list
    }

    filepath = f"{findings_dir}scenario_{scenario_letter.lower()}_findings.json"
    with open(filepath, "w") as f:
        json.dump(output, f, indent=2)

    print(f"Written: {filepath} ({critical} Critical, {high} High, {medium} Medium)")
    return output
```

---

## Process Summary

1. Load workbook with `load_workbook(filepath)`
2. Load baseline profile with `load_base_profile()`
3. For each signal domain (safety / ops / efficacy):
   - Compute scenario statistics using same method as baseline
   - Compare to baseline values
   - Call `get_severity()` for each metric
   - Build finding with `make_finding()` if severity is not None
4. Collect all findings into a list
5. Write with `write_findings()`
