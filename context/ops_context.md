# Operational Context — RBQM CO45042

## What to Detect

Scenario B injects operational pressure at specific sites. Look for these signals:

**Known problem sites in Scenario B:**
- **Slow data entry + low SDV%:** UK001, UK006, UK010
- **Visit window violations / missed assessments:** UK009, UK006

---

### 1. SDV% Below Target (Source Data Verification)
SDV is the process of verifying data in the clinical database against source documents. Low SDV% means data quality is at risk.

**Key sheets:** `site_quality_metrics`, `monitoring_reports`
**Key columns (site_quality_metrics):** `site_id`, `median_sdv_percent`, `sdv_target_percent` (in `sites` sheet)
**Key columns (monitoring_reports):** `site_id`, `sdv_percent`, `monitoring_visit_date`

**Analysis steps:**
1. Join `site_quality_metrics` with `sites` to get per-site SDV target
2. Compute gap: `target_sdv - actual_sdv` per site
3. Flag sites where actual SDV is >5 percentage points below target
4. Compare aggregate mean SDV% to `base_profile.json` → `ops.aggregate.mean_sdv_pct`
5. Track SDV% trend across monitoring visits in `monitoring_reports` — is it declining?

**Expected in Scenario B:** UK001/UK006/UK010 will show lower SDV%, more findings in monitoring reports.

---

### 2. Data Entry Lag
Delay between when an event occurs and when it is entered into the clinical database. High lag = operational risk.

**Key sheets:** `site_quality_metrics`, `monitoring_reports`
**Key columns:** `median_data_entry_days`

**Analysis steps:**
1. Compute per-site `median_data_entry_days` from `site_quality_metrics`
2. Compare to `base_profile.json` → `ops.per_site.[site_id].entry_days`
3. Flag sites with entry lag increase >40% (High) or >60% (Critical)
4. Check `monitoring_reports.median_data_entry_days` for trend over visits

**Expected in Scenario B:** UK001/UK006/UK010 will show increased data entry lag vs baseline.

---

### 3. Query Rate and Open Query Backlog
Queries are raised when data discrepancies are found. High query rate = data quality issues. Open query backlog = unresolved issues.

**Key sheets:** `queries`, `site_quality_metrics`
**Key columns (queries):** `site_id`, `status`, `field`, `opened_date`, `closed_date`
**Key columns (site_quality_metrics):** `query_rate_per_visit`, `open_queries`

**Analysis steps:**
1. Count open queries (status == "Open") per site from `queries` sheet
2. Compare to `base_profile.json` → `ops.per_site.[site_id].open_queries`
3. Compute query rate per visit from `site_quality_metrics.query_rate_per_visit`
4. Flag sites with query rate >40% above baseline rate
5. Flag sites with >5 open queries as High; >8 as Critical

**Expected in Scenario B:** More open queries at slow sites, especially for fields like `PRO_missing`, `sbp_mmHg`, `AST_U_L`.

---

### 4. Missed Assessments and Visit Window Violations
Protocol deviations related to missed or out-of-window visits affect data completeness.

**Key sheets:** `protocol_deviations`
**Key columns:** `site_id`, `subject_id`, `deviation_type`, `major`

**Analysis steps:**
1. Count deviations of type `"Missed assessment"` and `"Visit out of window"` per site
2. Compare to baseline deviation counts
3. Flag sites with >50% increase in missed assessment deviations
4. Flag subjects with multiple deviations as high-risk

**Expected in Scenario B:** UK009 and UK006 will show more visit window deviations.

---

### 5. RBM Risk Score
The `site_quality_metrics` sheet has a composite `rbm_risk_score_0_100` per site.

**Analysis steps:**
1. Compare per-site RBM risk scores to baseline
2. Flag any site with score increase >20 points as High

---

## Output Guidance

For operational findings in the JSON output:
- Domain: `"ops"`
- ID prefix: `"ops_001"`, `"ops_002"`, etc.
- Always name the specific site(s) in `affected_sites`
- For SDV% findings: include the target vs actual in `explanation`
- Group per-site findings into one finding per signal type (e.g. one finding for "low SDV% at UK001, UK006, UK010" rather than three separate findings)

## Clinical/Operational Significance (for CRO audience)

- **Low SDV%** means data supporting safety and efficacy conclusions may be unverified — a regulatory audit risk
- **High data entry lag** means the safety database is not current — delayed detection of safety signals
- **Open query backlog** means outstanding data corrections — data lock will be delayed
- **Missed assessments** at efficacy timepoints mean missing tumor response data — can bias ORR calculations
- **Site risk scores** feed into monitoring frequency decisions — high-risk sites need more frequent visits
