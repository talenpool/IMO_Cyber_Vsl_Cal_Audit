import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="IMO Maritime Cyber & Vessel Call Audit", layout="wide")

st.title("⚓ IMO Maritime Cyber Governance & Vessel Call Readiness Evaluator")
st.markdown("**Aligned with:** IMO Resolution MSC.428(98) • BIMCO Cyber Guidelines • ISO/IEC 42001 (AI) • COBIT 2019")
st.caption("Interactive Executive Diagnostic | Vessel Operations, Port Call SaaS & Shipboard IT/OT Governance")

# --- DETAILED CONTROL REPOSITORY ---
audit_catalog = [
    {
        "id": "VC-01",
        "domain": "1. Vessel Call & Port Ops Software (Shore IT)",
        "title": "Access & Identity Control (RBAC & PDA Segregation of Duties)",
        "framework": "COBIT 2019 DSS05.04 | NIST PR.AC",
        "context": "Vessel call platforms govern high-value Port Disbursement Accounts (PDAs), bunker stems, and crew/cargo manifests. Weak role separation exposes port agencies and operators to invoice fraud and unauthorized manifest tampering.",
        "verification": "Verify Role-Based Access Control (RBAC), MFA enforcement, dual-approval workflows for PDA fund releases, and automated access revocation when port agents or supercargoes rotate off a call.",
        "kri_metric": "Number of users holding conflicting PDA creation + approval rights (Target: 0)"
    },
    {
        "id": "VC-02",
        "domain": "1. Vessel Call & Port Ops Software (Shore IT)",
        "title": "API, EDI & Port Community System (PCS) Integrity",
        "framework": "COBIT 2019 DSS05.02 | BIMCO Sec. 4",
        "context": "Port call systems exchange EDIFACT, BAPLIE (stowage), and XML messages with Port Authorities, Terminals, and Customs. Intercepted or malformed payloads can misroute dangerous goods or inject malicious code.",
        "verification": "Audit TLS 1.3 encryption, mutual TLS (mTLS) / OAuth 2.0 API authentication, strict schema validation on incoming EDI files, and WAF protections.",
        "kri_metric": "Unauthenticated or schema-rejected EDI/API payload attempts per week"
    },
    {
        "id": "VC-03",
        "domain": "1. Vessel Call & Port Ops Software (Shore IT)",
        "title": "AI & Predictive ETA / Fuel Model Governance (ISO/IEC 42001)",
        "framework": "ISO/IEC 42001 Annex A.6/A.8 | COBIT BAI01",
        "context": "AI models predicting vessel ETA, Just-in-Time (JIT) berth slots, or fuel burn can cause costly steaming errors or missed tidal windows if telemetry drifts or models hallucinate.",
        "verification": "Confirm mandatory Human-in-the-Loop (HITL) overrides for the Master/Port Captain, documented AI System Impact Assessment (AIIA), and automated drift monitoring on AIS/weather feeds.",
        "kri_metric": "Predictive ETA model drift exceeding ±1.5 hours without human override"
    },
    {
        "id": "VC-04",
        "domain": "1. Vessel Call & Port Ops Software (Shore IT)",
        "title": "Statement of Facts (SOF) & Charter Party Non-Repudiation",
        "framework": "COBIT 2019 MEA02 | NIST DE.AE",
        "context": "Demurrage and despatch claims depend on exact UTC timestamps (NOR tendered, pilot boarded, cargo hoses disconnected). Editable database logs trigger legal disputes and revenue leakage.",
        "verification": "Verify immutable, append-only audit logs capturing User ID, UTC timestamp, IP/device signature, and before/after values for every SOF and disbursement modification.",
        "kri_metric": "Unlogged or retroactive timestamp edits on active Statement of Facts (Target: 0)"
    },
    {
        "id": "OT-01",
        "domain": "2. Shipboard IT/OT Segregation (IMO MSC.428(98))",
        "title": "Bridge & Engine OT Network Segmentation (Air-Gap / DMZ)",
        "framework": "IMO MSC.428(98) | BIMCO Sec. 4 | NIST PR.AC-5",
        "context": "If crew welfare Wi-Fi or ship administrative PCs share a flat network with ECDIS, AIS, GPS, or engine controls, a single phishing email can blind navigation or halt propulsion.",
        "verification": "Inspect shipboard network topologies and firewall rules confirming physical separation or hardware-enforced DMZs between Crew Wi-Fi, Ship Business IT, and Bridge/Engine OT VLANs.",
        "kri_metric": "Cross-VLAN packet attempts detected between Crew/IT and Bridge OT subnets"
    },
    {
        "id": "OT-02",
        "domain": "2. Shipboard IT/OT Segregation (IMO MSC.428(98))",
        "title": "Removable Media & Bridge ECDIS Hygiene",
        "framework": "BIMCO Access Control | COBIT 2019 DSS05.03",
        "context": "Pilots, port state inspectors, and technicians frequently use USB drives for ENC chart updates and diagnostics—historically the primary malware vector infecting bridge ECDIS consoles.",
        "verification": "Confirm physical port locks on bridge/engine USB ports and mandatory use of an air-gapped malware-scanning kiosk before transferring ENC updates to ECDIS.",
        "kri_metric": "Unscanned USB connection events logged on shipboard endpoints"
    },
    {
        "id": "OT-03",
        "domain": "2. Shipboard IT/OT Segregation (IMO MSC.428(98))",
        "title": "Satellite Communications (VSAT / Starlink) Hardening",
        "framework": "IMO MSC.428(98) | NIST PR.PT",
        "context": "High-speed LEO/GEO satellite connectivity exposes vessels to direct internet scanning and ransomware if modems and firewalls lack strict ingress filtering and VPN tunneling.",
        "verification": "Audit shipboard UTM firewall policies, verify encrypted VPN tunnels for ship-to-shore vessel call software syncs, and enforce QoS bandwidth isolation for operational telemetry.",
        "kri_metric": "Inbound unauthorized connection blocks at shipboard VSAT/Starlink firewall"
    },
    {
        "id": "OT-04",
        "domain": "2. Shipboard IT/OT Segregation (IMO MSC.428(98))",
        "title": "Third-Party OEM & Remote Vendor Access Governance",
        "framework": "COBIT 2019 APO10 | ISO/IEC 42001 Annex A.10",
        "context": "Engine OEMs and voyage software vendors often request remote satellite access while underway. Always-on vendor VPNs create severe supply-chain intrusion paths.",
        "verification": "Verify 'Just-in-Time' (JIT) vendor access controls: remote ports remain closed by default, requiring explicit Master/Chief Engineer activation and session logging.",
        "kri_metric": "Active persistent third-party remote tunnels open without active work orders"
    },
    {
        "id": "BC-01",
        "domain": "3. Incident Response & Continuity (Vessel & Shore)",
        "title": "Offline Fallback & Manual Port Clearance (< 2-Hour RTO)",
        "framework": "COBIT 2019 DSS04 | NIST RC.RP",
        "context": "If ransomware disables shore-side vessel call SaaS prior to port arrival, the Master and Agent must still file IMO FAL forms, book pilots/tugs, and clear customs without incurring anchorage demurrage.",
        "verification": "Test offline/air-gapped local data snapshots (synced every 6–12 hrs), pre-staged offline IMO FAL templates, and out-of-band sat-phone/VHF clearance workflows within a 2-hour RTO.",
        "kri_metric": "Hours elapsed since last verified offline vessel-call snapshot sync"
    },
    {
        "id": "BC-02",
        "domain": "3. Incident Response & Continuity (Vessel & Shore)",
        "title": "SMS-Integrated Cyber Drills & Tabletop Exercises",
        "framework": "IMO MSC.428(98) | BIMCO Sec. 6 | COBIT MEA03",
        "context": "IMO MSC.428(98) requires cyber risk management to be auditable within the vessel's Safety Management System (SMS) during DOC/SMC and Port State Control inspections.",
        "verification": "Review bi-annual joint ship-to-shore tabletop drill logs covering GPS/AIS spoofing, ECDIS freeze, and vessel call SaaS outage, including documented corrective actions.",
        "kri_metric": "Days overdue for scheduled bi-annual ship-to-shore cyber tabletop drill"
    },
    {
        "id": "BC-03",
        "domain": "3. Incident Response & Continuity (Vessel & Shore)",
        "title": "Maritime KRI Telemetry & Flag/Port Authority Escalation",
        "framework": "COBIT 2019 MEA01 | NIST DE.CM & RS.CO",
        "context": "Flag States (Panama, Liberia, Marshall Islands, UK MCA) and Port Authorities (USCG, Mawani, UAE) enforce strict reporting timelines for cyber events affecting safety or port ops.",
        "verification": "Verify automated KRI alerting for NMEA bridge data anomalies and EDI rejections linked directly to Flag State and Port Authority incident notification playbooks.",
        "kri_metric": "Mean Time to Detect (MTTD) & escalate critical OT/IT security alerts"
    }
]

df_controls = pd.DataFrame(audit_catalog)

# --- SIDEBAR: INTERACTIVE CLIENT SELF-ASSESSMENT ---
st.sidebar.header("Interactive Readiness Scoring")
st.sidebar.markdown("Rate current maturity per control (`0 = None`, `1 = Ad-hoc`, `2 = Defined`, `3 = Managed/Automated`):")

scores = {}
for item in audit_catalog:
    scores[item["id"]] = st.sidebar.slider(f"{item['id']}: {item['title'][:32]}...", 0, 3, 2)

df_controls["Maturity Score (0-3)"] = df_controls["id"].map(scores)

# --- TOP KPI / KGI / KRI SUMMARY ---
total_score = df_controls["Maturity Score (0-3)"].sum()
max_score = len(df_controls) * 3
readiness_pct = round((total_score / max_score) * 100, 1)
critical_gaps = len(df_controls[df_controls["Maturity Score (0-3)"] <= 1])

c1, c2, c3 = st.columns(3)
c1.metric("🎯 KGI: Overall IMO & Vessel Call Readiness", f"{readiness_pct}%", f"{total_score} / {max_score} Points")
c2.metric("⚡ KPI: Controls at Target Maturity (≥2)", f"{len(df_controls) - critical_gaps} / {len(df_controls)}")
c3.metric("🚨 KRI: High-Risk Remediation Gaps (Score ≤1)", f"{critical_gaps} Gaps", delta="Action Required" if critical_gaps > 0 else "Compliant", delta_color="inverse")

st.divider()

# --- DOMAIN RADAR CHART & FILTER ---
col_chart, col_filter = st.columns([1.1, 1])

with col_chart:
  domain_summary = df_controls.groupby("domain")["Maturity Score (0-3)"].mean().reset_index()
  fig = go.Figure()
  fig.add_trace(go.Scatterpolar(
  r=domain_summary["Maturity Score (0-3)"],
  theta=["1. Vessel Call SaaS (IT)", "2. Shipboard IT/OT", "3. Continuity & SMS"],
  fill='toself',
  name='Current Maturity'
  ))
  fig.add_trace(go.Scatterpolar(
  r=[2.5, 2.5, 2.5],
  theta=["1. Vessel Call SaaS (IT)", "2. Shipboard IT/OT", "3. Continuity & SMS"],
  fill='none',
  line=dict(dash='dash', color='green'),
  name='Audit Pass Baseline (2.5)'
  ))
  fig.update_layout(
  polar=dict(radialaxis=dict(visible=True, range=[0, 3])),
  title="IMO & Maritime Cyber Domain Maturity Profile",
  height=350
  )
  st.plotly_chart(fig, use_container_width=True)
with col_filter:
  st.subheader("Filter Audit Specification")
  selected_domain = st.selectbox("Select Governance Domain", ["All Domains"] + list(df_controls["domain"].unique()))
  only_gaps = st.checkbox("Show Only Critical Gaps (Score ≤ 1)")
  st.info("💡 Advisory Note: Click any control below to inspect the Maritime Operational Context, Technical Audit Verification Steps, and Board KRI Metric.")

--- DETAILED EXPANDABLE CONTROL CARDS ---

filtered_df = df_controls.copy()
if selected_domain != "All Domains":
  filtered_df = filtered_df[filtered_df["domain"] == selected_domain]
if only_gaps:
  filtered_df = filtered_df[filtered_df["Maturity Score (0-3)"] <= 1]
  st.subheader(f"Detailed Control Specifications ({len(filtered_df)} Controls)")
for _, row in filtered_df.iterrows():
  status_icon = "✅" if row["Maturity Score (0-3)"] >= 2 else ("⚠️" if row["Maturity Score (0-3)"] == 1 else "🚨")
with st.expander(f"{status_icon} [{row['id']}] {row['title']} — Score: {row['Maturity Score (0-3)']}/3  |  ({row['framework']})", expanded=(row["Maturity Score (0-3)"] <= 1)):
  st.markdown(f"Domain: {row['domain']}")
  st.markdown(f"⚓ Maritime Operational Context: {row['context']}")
  st.markdown(f"🔍 Technical Audit Verification: {row['verification']}")
  st.markdown(f"📊 Key Risk Indicator (KRI): {row['kri_metric']}")
