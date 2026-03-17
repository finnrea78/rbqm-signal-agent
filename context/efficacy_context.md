# Efficacy Context — RBQM CO45042

## What to Detect

Scenario C injects a strong efficacy signal on the experimental arm. Look for these signals:

**Trial arms:**
- **Experimental:** `Divarasib+Pembrolizumab`
- **Control:** `Pembrolizumab+Chemo` (Carboplatin or Cisplatin)

---

### 1. Objective Response Rate (ORR) Uplift
ORR = proportion of subjects with CR (Complete Response) or PR (Partial Response) as best response on RECIST.

**Key sheets:** `tumor_assessments`, `subjects`
**Key columns (tumor_assessments):** `subject_id`, `response_recist`, `weeks_from_rand`
**Key columns (subjects):** `subject_id`, `arm`

**Analysis steps:**
1. Join `tumor_assessments` with `subjects` on `subject_id` to get arm assignment
2. For each subject, identify best overall response (BOR): best RECIST category seen across all assessments
   - Priority order: CR > PR > SD > PD
3. Compute ORR per arm: `(CR_count + PR_count) / total_subjects * 100`
4. Compare to `base_profile.json` → `efficacy.exp_arm.ORR_pct` and `efficacy.ctl_arm.ORR_pct`
5. Flag if EXP arm ORR increases >20% relative to baseline ORR

**Expected in Scenario C:** EXP arm CR ~10%, PR ~48% → ORR ~58% vs baseline ~35%.

---

### 2. Progressive Disease (PD) Rate Reduction
Fewer subjects progressing (PD as best response) on the experimental arm is a strong efficacy signal.

**Analysis steps:**
1. Using best overall response data from step above
2. Compute PD% per arm: `PD_count / total_subjects * 100`
3. Compare EXP arm PD% to baseline
4. Flag if PD rate drops >20% relative to baseline

**Expected in Scenario C:** EXP arm PD as BOR drops significantly vs baseline.

---

### 3. Response Distribution by Assessment Week
Track how responses shift over time — delayed PD on the experimental arm means durable responses.

**Key sheets:** `tumor_assessments`
**Key columns:** `response_recist`, `weeks_from_rand`, `subject_id`

**Analysis steps:**
1. Group assessments by `weeks_from_rand` (assessments at 6, 12, 18, 24 weeks)
2. Compute CR/PR/SD/PD distribution at each timepoint per arm
3. Compare to baseline distribution at each week
4. Flag if EXP arm shows more CR/PR and less PD at week 12+ vs baseline

**Expected in Scenario C:** More sustained responses (SD→PR) and fewer SD→PD transitions on EXP arm.

---

### 4. Discontinuation Pattern
Efficacy signals may reduce discontinuation due to disease progression. Check if fewer subjects discontinued for "Radiographic progression" on EXP arm.

**Key sheets:** `subjects`
**Key columns:** `disc_reason`, `discontinued`, `arm`

**Analysis steps:**
1. Count subjects discontinued with `disc_reason == "Radiographic progression"` per arm
2. Compare to baseline
3. Flag if EXP arm shows >20% fewer progression-related discontinuations

**Expected in Scenario C:** Fewer EXP arm subjects discontinuing for progression, consistent with delayed PD.

---

## Important: Always Split by Arm

Every efficacy calculation must be done **separately for EXP and CTL arms**. Do not compute overall (pooled) ORR — it is clinically meaningless for a randomized trial.

**Arm labels in data:**
- EXP: `"Divarasib+Pembrolizumab"`
- CTL: `"Pembrolizumab+Chemo"` (some subjects use Carboplatin, some Cisplatin — treat as one CTL arm)

---

## Output Guidance

For efficacy findings in the JSON output:
- Domain: `"efficacy"`
- ID prefix: `"efficacy_001"`, `"efficacy_002"`, etc.
- Always specify which arm the finding applies to in `signal` and `explanation`
- Include absolute ORR values (not just % change) in `explanation`
- `affected_subjects` can be omitted for aggregate arm-level findings — use `affected_sites: ["all"]` instead

## Clinical/Regulatory Significance (for CRO audience)

- **ORR uplift** on experimental arm is the primary interim efficacy endpoint for this trial
- A strong efficacy signal may trigger **early stopping rules** (futility or superiority crossing)
- **Delayed PD** on EXP arm is evidence of durable response — important for overall survival (OS) projections
- **Cross-arm ORR comparison** is what regulators and the DSMB will scrutinize at interim analysis
- Detecting this signal early gives the sponsor visibility to prepare for a potential unblinding decision
