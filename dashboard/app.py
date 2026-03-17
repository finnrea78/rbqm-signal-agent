"""
RBQM Signal Detection Dashboard — CO45042 Krascendo2
Reads findings JSON files written by the Claude Code agent.
"""

import json
import os
from datetime import date
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ─── Paths ────────────────────────────────────────────────────────────────────

FINDINGS_DIR = Path(__file__).parent.parent / "findings"

SCENARIOS = {
    "base": {
        "label": "Base Dataset",
        "description": "Clean synthetic baseline — 80 subjects, 11 UK sites",
        "color": "#6c757d",
        "file": None,
    },
    "a": {
        "label": "Scenario A — Safety",
        "description": "Safety/Tolerability stress: hepatic signals, AE severity, dose interruptions",
        "color": "#dc3545",
        "file": FINDINGS_DIR / "scenario_a_findings.json",
    },
    "b": {
        "label": "Scenario B — Operational",
        "description": "Operational pressure: slow sites (UK001/UK006/UK010), low SDV%, query backlog",
        "color": "#fd7e14",
        "file": FINDINGS_DIR / "scenario_b_findings.json",
    },
    "c": {
        "label": "Scenario C — Efficacy",
        "description": "Efficacy signal: high ORR on experimental arm, delayed progression",
        "color": "#198754",
        "file": FINDINGS_DIR / "scenario_c_findings.json",
    },
}

SEVERITY_COLORS = {
    "Critical": "#dc3545",
    "High": "#fd7e14",
    "Medium": "#ffc107",
}

SEVERITY_ORDER = ["Critical", "High", "Medium"]


# ─── Data Loading ─────────────────────────────────────────────────────────────

@st.cache_data
def load_findings(scenario_key):
    filepath = SCENARIOS[scenario_key]["file"]
    if filepath is None or not filepath.exists():
        return None
    with open(filepath) as f:
        return json.load(f)


@st.cache_data
def load_base_profile():
    filepath = FINDINGS_DIR / "base_profile.json"
    if not filepath.exists():
        return None
    with open(filepath) as f:
        return json.load(f)


def get_domain_findings(findings_data, domain):
    if not findings_data:
        return []
    return [f for f in findings_data.get("findings", []) if f["domain"] == domain]


# ─── UI Components ────────────────────────────────────────────────────────────

def severity_badge(severity):
    colors = {"Critical": "#dc3545", "High": "#fd7e14", "Medium": "#ffc107"}
    text_colors = {"Critical": "white", "High": "white", "Medium": "#212529"}
    bg = colors.get(severity, "#6c757d")
    fg = text_colors.get(severity, "white")
    return (
        f'<span style="background:{bg};color:{fg};padding:2px 10px;'
        f'border-radius:4px;font-weight:bold;font-size:0.8em;">'
        f"{severity.upper()}</span>"
    )


def finding_card(finding):
    sev = finding.get("severity", "Medium")
    badge = severity_badge(sev)
    signal = finding.get("signal", "Unknown Signal")
    explanation = finding.get("explanation", "")
    baseline = finding.get("metric_baseline")
    scenario_val = finding.get("metric_scenario")
    pct = finding.get("pct_change")
    metric_label = finding.get("metric_label", "Metric")
    affected_sites = finding.get("affected_sites", [])
    affected_subjects = finding.get("affected_subjects", [])

    site_str = ", ".join(affected_sites[:5]) if affected_sites else "—"
    subj_count = len(affected_subjects)

    metric_html = ""
    if baseline is not None and scenario_val is not None:
        direction = "▲" if pct and pct > 0 else "▼"
        pct_str = f"{direction} {abs(pct):.1f}%" if pct is not None else ""
        metric_html = (
            f"<div style='margin:8px 0;font-size:0.9em;color:#555;'>"
            f"<b>{metric_label}:</b> "
            f"<span style='color:#6c757d;'>Baseline {baseline:.2f}</span> → "
            f"<span style='font-weight:bold;'>{scenario_val:.2f}</span> "
            f"<span style='color:{SEVERITY_COLORS.get(sev, '#333')};'>{pct_str}</span>"
            f"</div>"
        )

    subjects_html = ""
    if subj_count > 0:
        subjects_html = (
            f"<div style='font-size:0.85em;color:#777;margin-top:4px;'>"
            f"Subjects affected: <b>{subj_count}</b>"
            f"</div>"
        )

    sites_html = ""
    if affected_sites and affected_sites != ["all"]:
        sites_html = (
            f"<div style='font-size:0.85em;color:#777;'>"
            f"Sites: <b>{site_str}</b>"
            f"</div>"
        )

    st.markdown(
        f"""
        <div style='border:1px solid #e0e0e0;border-left:4px solid {SEVERITY_COLORS.get(sev, '#999')};
                    border-radius:6px;padding:14px 18px;margin-bottom:12px;background:#fafafa;'>
            <div style='display:flex;align-items:center;gap:10px;margin-bottom:6px;'>
                {badge}
                <span style='font-weight:600;font-size:1.0em;'>{signal}</span>
            </div>
            {metric_html}
            <div style='font-size:0.95em;color:#333;margin-top:6px;'>{explanation}</div>
            {subjects_html}
            {sites_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def no_findings_message(domain):
    st.info(
        f"No {domain} findings detected in this scenario, "
        f"or findings file has not been generated yet. "
        f"Ask Claude Code to run the analysis for this scenario."
    )


# ─── Chart Builders ───────────────────────────────────────────────────────────

def chart_ae_severity(base_profile, findings_data):
    """Stacked bar: AE severity distribution base vs scenario."""
    base_dist = base_profile.get("safety", {}).get("ae_severity_dist", {}) if base_profile else {}
    scenario_dist = {}

    if findings_data:
        for f in findings_data.get("findings", []):
            if f.get("signal", "").startswith("Adverse Event Severity"):
                for sev in ["Mild", "Moderate", "Severe"]:
                    if sev.lower() in f.get("signal", "").lower():
                        scenario_dist[sev] = f.get("metric_scenario", 0)

    severities = ["Mild", "Moderate", "Severe"]
    base_vals = [base_dist.get(s, 0) for s in severities]
    scen_vals = [scenario_dist.get(s, base_dist.get(s, 0)) for s in severities]

    fig = go.Figure()
    colors_ae = {"Mild": "#28a745", "Moderate": "#ffc107", "Severe": "#dc3545"}
    for i, sev in enumerate(severities):
        fig.add_trace(go.Bar(
            name=sev,
            x=["Baseline", "Scenario"],
            y=[base_vals[i], scen_vals[i]],
            marker_color=colors_ae[sev],
        ))

    fig.update_layout(
        barmode="stack",
        title="AE Severity Distribution",
        height=300,
        margin=dict(t=40, b=20, l=20, r=20),
        legend=dict(orientation="h", y=-0.2),
    )
    return fig


def chart_alt_mean(base_profile, findings_data):
    """Bar chart: mean ALT baseline vs scenario."""
    base_alt = base_profile.get("safety", {}).get("mean_alt_exp", 0) if base_profile else 0
    scen_alt = base_alt

    if findings_data:
        for f in findings_data.get("findings", []):
            if "ALT" in f.get("signal", "") and f.get("metric_scenario") is not None:
                scen_alt = f["metric_scenario"]
                break

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=["Baseline", "Scenario"],
        y=[base_alt, scen_alt],
        marker_color=["#6c757d", "#dc3545" if scen_alt > base_alt * 1.2 else "#28a745"],
        text=[f"{v:.1f}" for v in [base_alt, scen_alt]],
        textposition="auto",
    ))
    fig.add_hline(y=80, line_dash="dash", line_color="#fd7e14",
                  annotation_text="Dose reduction threshold (80 U/L)")
    fig.update_layout(
        title="Mean ALT — Experimental Arm (U/L)",
        height=300,
        margin=dict(t=40, b=20, l=20, r=20),
        showlegend=False,
    )
    return fig


def chart_sdv_per_site(base_profile, findings_data):
    """Bar chart: per-site SDV% baseline vs scenario."""
    base_sites = base_profile.get("ops", {}).get("per_site", {}) if base_profile else {}
    site_ids = sorted(base_sites.keys())

    base_sdv = [base_sites[s]["sdv_pct"] for s in site_ids]

    # Try to get scenario per-site SDV from findings explanation (approximate)
    scen_sdv = list(base_sdv)  # default to baseline
    if findings_data:
        for f in findings_data.get("findings", []):
            if f.get("domain") == "ops" and "SDV" in f.get("signal", ""):
                for i, site in enumerate(site_ids):
                    if site in f.get("affected_sites", []):
                        pct = f.get("pct_change", 0) or 0
                        scen_sdv[i] = base_sdv[i] * (1 + pct / 100)

    colors = [
        "#dc3545" if scen_sdv[i] < base_sdv[i] * 0.95 else "#28a745"
        for i in range(len(site_ids))
    ]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Baseline", x=site_ids, y=base_sdv,
        marker_color="#6c757d", opacity=0.6,
    ))
    fig.add_trace(go.Bar(
        name="Scenario", x=site_ids, y=scen_sdv,
        marker_color=colors,
    ))
    fig.update_layout(
        barmode="group",
        title="SDV% Per Site",
        height=300,
        margin=dict(t=40, b=20, l=20, r=20),
        legend=dict(orientation="h", y=-0.2),
    )
    return fig


def chart_orr_by_arm(base_profile, findings_data):
    """Grouped bar: ORR baseline vs scenario, EXP vs CTL."""
    base_eff = base_profile.get("efficacy", {}) if base_profile else {}
    base_exp_orr = base_eff.get("exp_arm", {}).get("ORR_pct", 0)
    base_ctl_orr = base_eff.get("ctl_arm", {}).get("ORR_pct", 0)

    scen_exp_orr = base_exp_orr
    scen_ctl_orr = base_ctl_orr

    if findings_data:
        for f in findings_data.get("findings", []):
            if "ORR" in f.get("signal", ""):
                if "EXP" in f.get("signal", "") or "experimental" in f.get("explanation", "").lower():
                    if f.get("metric_scenario") is not None:
                        scen_exp_orr = f["metric_scenario"]
                elif "CTL" in f.get("signal", "") or "control" in f.get("explanation", "").lower():
                    if f.get("metric_scenario") is not None:
                        scen_ctl_orr = f["metric_scenario"]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="EXP Arm (Divarasib+Pembro)",
        x=["Baseline", "Scenario"],
        y=[base_exp_orr, scen_exp_orr],
        marker_color=["#6c757d", "#198754"],
        text=[f"{v:.1f}%" for v in [base_exp_orr, scen_exp_orr]],
        textposition="auto",
    ))
    fig.add_trace(go.Bar(
        name="CTL Arm (Pembro+Chemo)",
        x=["Baseline", "Scenario"],
        y=[base_ctl_orr, scen_ctl_orr],
        marker_color=["#adb5bd", "#0d6efd"],
        text=[f"{v:.1f}%" for v in [base_ctl_orr, scen_ctl_orr]],
        textposition="auto",
    ))
    fig.update_layout(
        barmode="group",
        title="Objective Response Rate (ORR) by Arm",
        yaxis_title="ORR (%)",
        height=300,
        margin=dict(t=40, b=20, l=20, r=20),
        legend=dict(orientation="h", y=-0.25),
    )
    return fig


# ─── PDF Export ───────────────────────────────────────────────────────────────

def generate_pdf(scenario_key, findings_data, base_profile):
    """Generate a PDF report using reportlab. Returns bytes."""
    from io import BytesIO
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import (
        HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    )

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("Title", parent=styles["Heading1"],
                                  fontSize=18, spaceAfter=6)
    h2_style = ParagraphStyle("H2", parent=styles["Heading2"],
                               fontSize=13, spaceAfter=4, spaceBefore=12)
    body_style = ParagraphStyle("Body", parent=styles["Normal"],
                                fontSize=10, spaceAfter=4)
    small_style = ParagraphStyle("Small", parent=styles["Normal"],
                                  fontSize=8.5, textColor=colors.grey)

    sev_colors_rl = {
        "Critical": colors.HexColor("#dc3545"),
        "High": colors.HexColor("#fd7e14"),
        "Medium": colors.HexColor("#ffc107"),
    }

    story = []

    # ── Page 1: Executive Summary ────────────────────────────────────────────
    story.append(Paragraph("RBQM Signal Detection Report", title_style))
    story.append(Paragraph("CO45042 Krascendo2 — UK Sites", styles["Heading2"]))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(f"Analysis date: {date.today()}", small_style))
    story.append(Paragraph(f"Scenario: {SCENARIOS[scenario_key]['label']}", small_style))
    story.append(Paragraph(SCENARIOS[scenario_key]['description'], small_style))
    story.append(HRFlowable(width="100%", spaceAfter=8))

    if findings_data:
        summary = findings_data.get("summary", {})
        table_data = [
            ["Scenario", "Critical", "High", "Medium", "Total"],
            [
                findings_data.get("scenario_name", "—"),
                str(summary.get("critical", 0)),
                str(summary.get("high", 0)),
                str(summary.get("medium", 0)),
                str(summary.get("total", 0)),
            ],
        ]
        t = Table(table_data, colWidths=[8*cm, 2.5*cm, 2.5*cm, 2.5*cm, 2*cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#343a40")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8f9fa")]),
        ]))
        story.append(Paragraph("Finding Summary", h2_style))
        story.append(t)
        story.append(Spacer(1, 0.5*cm))

    # ── Pages 2+: Findings ───────────────────────────────────────────────────
    if findings_data:
        for domain_label, domain_key in [
            ("Safety Findings", "safety"),
            ("Operational Findings", "ops"),
            ("Efficacy Findings", "efficacy"),
        ]:
            domain_findings = get_domain_findings(findings_data, domain_key)
            if not domain_findings:
                continue

            story.append(HRFlowable(width="100%", spaceAfter=4))
            story.append(Paragraph(domain_label, h2_style))

            for finding in sorted(
                domain_findings,
                key=lambda f: SEVERITY_ORDER.index(f.get("severity", "Medium"))
            )[:3]:
                sev = finding.get("severity", "Medium")
                rl_color = sev_colors_rl.get(sev, colors.grey)

                finding_table_data = [
                    [
                        Paragraph(f"<b>{sev.upper()}</b>", body_style),
                        Paragraph(f"<b>{finding.get('signal', '')}</b>", body_style),
                    ]
                ]
                ft = Table(finding_table_data, colWidths=[3*cm, 13.5*cm])
                ft.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (0, 0), rl_color),
                    ("TEXTCOLOR", (0, 0), (0, 0),
                     colors.white if sev in ("Critical", "High") else colors.black),
                    ("BACKGROUND", (1, 0), (1, 0), colors.HexColor("#f8f9fa")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
                    ("ALIGN", (0, 0), (0, 0), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]))
                story.append(ft)

                if finding.get("metric_baseline") is not None:
                    story.append(Paragraph(
                        f"Baseline: {finding['metric_baseline']:.2f} → "
                        f"Scenario: {finding['metric_scenario']:.2f} "
                        f"({'+' if (finding.get('pct_change') or 0) > 0 else ''}"
                        f"{finding.get('pct_change', 0):.1f}%)",
                        small_style
                    ))

                story.append(Paragraph(finding.get("explanation", ""), body_style))

                sites = finding.get("affected_sites", [])
                if sites and sites != ["all"]:
                    story.append(Paragraph(f"Sites: {', '.join(sites[:5])}", small_style))

                story.append(Spacer(1, 0.3*cm))

    doc.build(story)
    return buffer.getvalue()


# ─── Main App ─────────────────────────────────────────────────────────────────

def main():
    st.set_page_config(
        page_title="RBQM Signal Detection — CO45042",
        page_icon="🔬",
        layout="wide",
    )

    # ── Sidebar ──────────────────────────────────────────────────────────────
    with st.sidebar:
        st.title("RBQM Dashboard")
        st.caption("CO45042 Krascendo2 · UK Sites")
        st.divider()

        scenario_options = {k: v["label"] for k, v in SCENARIOS.items() if k != "base"}
        selected = st.selectbox(
            "Select Scenario",
            options=list(scenario_options.keys()),
            format_func=lambda k: scenario_options[k],
        )

        st.divider()
        st.caption("**Trial:** CO45042 Krascendo2")
        st.caption("**Sites:** 11 UK sites")
        st.caption("**Subjects:** 80 (42 EXP / 38 CTL)")
        st.caption("**Agent:** Claude Code + RBQM workspace")
        st.divider()

        if st.button("Refresh findings", use_container_width=True):
            st.cache_data.clear()
            st.rerun()

    # ── Load data ─────────────────────────────────────────────────────────────
    findings = load_findings(selected)
    base_profile = load_base_profile()

    scenario_info = SCENARIOS[selected]

    # ── Header ────────────────────────────────────────────────────────────────
    col_title, col_badges = st.columns([3, 2])
    with col_title:
        st.title(f"🔬 {scenario_info['label']}")
        st.caption(scenario_info["description"])

    with col_badges:
        if findings:
            summary = findings.get("summary", {})
            c1, c2, c3 = st.columns(3)
            with c1:
                st.metric("Critical", summary.get("critical", 0))
            with c2:
                st.metric("High", summary.get("high", 0))
            with c3:
                st.metric("Medium", summary.get("medium", 0))
        else:
            st.warning(
                "No findings file found for this scenario.\n\n"
                "Ask Claude Code: *\"Run full analysis for Scenario "
                f"{selected.upper()}\"*"
            )

    if not findings and not base_profile:
        st.info(
            "**Getting started:**\n\n"
            "1. Ask Claude Code: *\"Profile the baseline\"*\n"
            "2. Then: *\"Run full analysis\"*\n"
            "3. Refresh this page\n\n"
            "The agent reads `data/` and writes JSON to `findings/`."
        )
        return

    st.divider()

    # ── PDF Export ────────────────────────────────────────────────────────────
    if findings:
        pdf_bytes = generate_pdf(selected, findings, base_profile)
        filename = f"RBQM_CO45042_Scenario{selected.upper()}_{date.today()}.pdf"
        st.download_button(
            label="Export PDF Report",
            data=pdf_bytes,
            file_name=filename,
            mime="application/pdf",
            type="primary",
        )

    st.divider()

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab_safety, tab_ops, tab_efficacy = st.tabs(["Safety", "Operational", "Efficacy"])

    # ── Safety Tab ────────────────────────────────────────────────────────────
    with tab_safety:
        safety_findings = get_domain_findings(findings, "safety") if findings else []

        col_left, col_right = st.columns([1.2, 1])

        with col_left:
            st.subheader("Safety Findings")
            if safety_findings:
                for f in sorted(safety_findings,
                                key=lambda x: SEVERITY_ORDER.index(x.get("severity", "Medium"))):
                    finding_card(f)
            else:
                no_findings_message("safety")

        with col_right:
            if base_profile:
                st.plotly_chart(
                    chart_alt_mean(base_profile, findings),
                    use_container_width=True,
                )
                st.plotly_chart(
                    chart_ae_severity(base_profile, findings),
                    use_container_width=True,
                )

    # ── Ops Tab ───────────────────────────────────────────────────────────────
    with tab_ops:
        ops_findings = get_domain_findings(findings, "ops") if findings else []

        col_left, col_right = st.columns([1.2, 1])

        with col_left:
            st.subheader("Operational Findings")
            if ops_findings:
                for f in sorted(ops_findings,
                                key=lambda x: SEVERITY_ORDER.index(x.get("severity", "Medium"))):
                    finding_card(f)
            else:
                no_findings_message("operational")

        with col_right:
            if base_profile:
                st.plotly_chart(
                    chart_sdv_per_site(base_profile, findings),
                    use_container_width=True,
                )

    # ── Efficacy Tab ──────────────────────────────────────────────────────────
    with tab_efficacy:
        efficacy_findings = get_domain_findings(findings, "efficacy") if findings else []

        col_left, col_right = st.columns([1.2, 1])

        with col_left:
            st.subheader("Efficacy Findings")
            if efficacy_findings:
                for f in sorted(efficacy_findings,
                                key=lambda x: SEVERITY_ORDER.index(x.get("severity", "Medium"))):
                    finding_card(f)
            else:
                no_findings_message("efficacy")

        with col_right:
            if base_profile:
                st.plotly_chart(
                    chart_orr_by_arm(base_profile, findings),
                    use_container_width=True,
                )


if __name__ == "__main__":
    main()
