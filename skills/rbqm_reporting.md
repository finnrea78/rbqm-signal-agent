# Skill: RBQM Reporting

## Purpose

This skill defines how to write clear, CRO-audience findings explanations and how to structure output for the Streamlit dashboard and PDF reports.

---

## Writing Good Findings Explanations

### Principles

1. **Lead with the signal** — state what changed before saying why it matters
2. **Include numbers** — always give absolute values AND % change
3. **Name specific subjects/sites** when possible (up to 5 max, then "and N others")
4. **State clinical meaning** — what does this mean for the trial?
5. **Keep it to 2-3 sentences max**

### Templates by Domain

**Safety — Lab value elevation:**
> "Mean [metric] in the [EXP/CTL] arm cycles [X–Y] is [N]% above baseline ([X] U/L vs [baseline] U/L). [N] of [total] subjects showed [metric] above [threshold] U/L at least once. This is consistent with [clinical context] and may trigger protocol-defined dose modification."

**Safety — AE severity shift:**
> "Severe adverse events increased from [baseline count] ([baseline %]%) to [scenario count] ([scenario %]%). [Specific AE terms if notable]. This represents a [%] increase in Severe AE rate that warrants review by the safety monitoring committee."

**Safety — Dose interruptions:**
> "Divarasib dose holds/interruptions increased from [baseline] to [scenario] events across [N] subjects ([specific sites if clustered]). This pattern is consistent with hepatic toxicity triggering protocol step-down criteria."

**Ops — SDV%:**
> "[Site(s)] achieved SDV of [X]% against a [target]% target — [N] percentage points below target. Across [N] monitoring visits, SDV has [declined/remained low]. This means [X%] of data at these sites has not been source-verified."

**Ops — Data entry lag:**
> "Median data entry lag at [site(s)] is [N] days, a [%] increase from the [baseline] day baseline. Delayed data entry reduces the timeliness of safety signal detection and may delay data lock."

**Ops — Query backlog:**
> "[N] queries remain open at [site(s)], with a query rate of [X] per visit against a baseline rate of [Y]. Fields most commonly queried: [field list]. Resolution of open queries is required before data lock."

**Efficacy — ORR uplift:**
> "Objective Response Rate on the experimental arm (Divarasib+Pembrolizumab) is [X]% ([CR+PR out of total] subjects), compared to [baseline]% in the baseline dataset — a [%] relative increase. This is driven by more Complete Responses ([baseline CR] → [scenario CR]) and Partial Responses ([baseline PR] → [scenario PR])."

**Efficacy — PD rate reduction:**
> "Progressive disease as best overall response dropped from [baseline]% to [scenario]% on the experimental arm — [N] fewer subjects with PD as their best response. This is consistent with delayed disease progression and durable responses on the experimental arm."

---

## Severity Badges for Dashboard

Use these exact strings so the dashboard can apply correct color styling:

| Severity | Display text | Color |
|----------|-------------|-------|
| Critical | `CRITICAL` | Red |
| High | `HIGH` | Orange |
| Medium | `MEDIUM` | Yellow |

---

## Summary Report Structure

When writing a full summary (for PDF export), structure content as:

### Page 1 — Executive Summary
- Trial: CO45042 Krascendo2
- Analysis date
- Scenarios analyzed
- Finding counts table: Scenario | Critical | High | Medium | Total
- 2-sentence overall interpretation per scenario

### Page 2 — Top Safety Findings
- Up to 3 safety findings (Critical first, then High)
- Each: signal name, severity badge, metric comparison, explanation

### Page 3 — Top Ops & Efficacy Findings
- Up to 3 operational findings
- Up to 3 efficacy findings

---

## JSON Formatting Rules

- All floating point values: round to 2 decimal places
- Percentages: round to 1 decimal place
- Dates: ISO format `"YYYY-MM-DD"`
- Subject IDs: include site prefix (e.g. `"UK003-001"`, not just `"001"`)
- Site IDs: use exact IDs from data (e.g. `"UK001"`, not `"Site 1"`)
- Lists capped at 20 items for `affected_subjects`; if more, include count in explanation
