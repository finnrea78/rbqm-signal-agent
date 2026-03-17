# Safety Context — RBQM CO45042

## What to Detect

Scenario A injects safety/tolerability stress. Look for these signals:

### 1. Hepatic Enzyme Elevation (Primary Safety Signal)
Divarasib has a known hepatic toxicity profile. ALT and AST elevation is the primary safety concern.

**Key sheets:** `labs`
**Key columns:** `ALT_U_L`, `AST_U_L`, `subject_id`, `site_id`, `cycle`, `visit_date`

**Analysis steps:**
1. Filter to experimental arm subjects (join `labs` with `subjects` on `subject_id`, filter `arm == "Divarasib+Pembrolizumab"`)
2. Focus on cycles 1–4 (where elevation is injected in Scenario A)
3. Compute mean ALT and AST per arm per cycle
4. Compare to `base_profile.json` → `safety.mean_alt_exp`
5. Flag subjects with ANY ALT reading >80 U/L (dose reduction threshold per protocol)
6. Flag subjects with ANY ALT reading >120 U/L (3× ULN — Critical regardless of % change)

**Expected in Scenario A:** ~30% probability of ALT/AST elevation in EXP arm C1–C4. More dose reductions triggered.

---

### 2. Adverse Event Severity Distribution
Check whether the proportion of Severe AEs has increased vs baseline.

**Key sheets:** `adverse_events`
**Key columns:** `severity`, `serious`, `ae_term`, `relatedness`, `subject_id`

**Analysis steps:**
1. Compute Mild/Moderate/Severe counts and percentages
2. Compare to base_profile `ae_severity_dist`
3. Flag if Severe % increases >40% (e.g. base 5% Severe → scenario 7.5%+ = High)
4. Flag any increase in SAE count (column `serious == 1`)
5. Highlight immune-related AE terms: `Myocarditis`, `Hypothyroidism`, `Transaminitis`, `Colitis`, `Pneumonitis`

**Expected in Scenario A:** AE multiplier ~1.15 — more Severe AEs, slightly more immune-related AEs.

---

### 3. Drug Dose Interruptions
Divarasib dose holds/reductions are triggered by hepatic toxicity. Check `EX` sheet for dose interruptions.

**Key sheets:** `EX`
**Key columns:** `drug`, `status`, `subject_id`, `cycle`

**Analysis steps:**
1. Filter to `drug == "Divarasib"` and `status != "Given"` (i.e. Held or Interrupted)
2. Count unique subjects with at least one interruption
3. Count total interruption events
4. Compare to baseline interruption count in `base_profile.json` → `safety.dose_interruptions`
5. Flag if count increases >40%

**Expected in Scenario A:** Divarasib step-down common when ALT >80 U/L — more holds vs baseline.

---

### 4. QTc Interval (Cardiac Safety)
Secondary safety signal. Check for QTcF prolongation.

**Key sheets:** `ECG`
**Key columns:** `qtcF_ms`, `abnormal`, `subject_id`, `cycle`

**Analysis steps:**
1. Compute mean QTcF ms
2. Count subjects with QTcF >450 ms (borderline prolonged)
3. Count subjects with QTcF >500 ms (Critical — regulatory concern)
4. Flag any increase vs baseline

---

## Output Guidance

For safety findings in the JSON output:
- Domain: `"safety"`
- ID prefix: `"safety_001"`, `"safety_002"`, etc.
- Always specify whether finding is in EXP arm, CTL arm, or both
- For ALT findings: include cycle range in `metric_label`
- For AE findings: include AE term list in `explanation` if specific terms are elevated

## Clinical Significance (for CRO audience)

- **ALT elevation** in a Divarasib trial is a **regulatory concern** — triggers protocol-defined dose modification
- **Hepatotoxicity** is a labeled adverse reaction — any upward trend must be flagged in interim safety reviews
- **Myocarditis** is a rare but life-threatening immune checkpoint reaction — any occurrence should be Critical
- **SAE increase** affects the Data Safety Monitoring Board (DSMB) review agenda
