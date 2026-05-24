"""
WellReport AI - Web Interface
Run: streamlit run streamlit_app.py
"""

import streamlit as st
import tempfile
import os
from generate_dmr import read_dmr, generate_summary, generate_pdf

# ── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="WellReport AI",
    page_icon="🛢️",
    layout="centered"
)

# ── HEADER ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style='background-color:#0a2463;padding:20px;border-radius:8px;margin-bottom:20px'>
    <h2 style='color:white;margin:0'>🛢️ WellReport AI</h2>
    <p style='color:#cce0ff;margin:0'>Daily Morning Report — Automated Analysis</p>
</div>
""", unsafe_allow_html=True)

st.markdown("### Upload your DMR Excel file")
st.caption("Supports Sonatrach / ENTP standard DMR format (.xlsx)")

# ── API KEY INPUT ─────────────────────────────────────────────────────────────
with st.expander("⚙️ API Settings (optional)"):
    api_key = st.text_input(
        "Anthropic API Key",
        type="password",
        placeholder="sk-ant-...",
        help="Leave empty to use template-based summary"
    )
    if api_key:
        os.environ["ANTHROPIC_API_KEY"] = api_key

# ── FILE UPLOAD ───────────────────────────────────────────────────────────────
uploaded_file = st.file_uploader(
    "Drop your Excel file here",
    type=["xlsx"],
    help="Must be a standard DMR Excel file"
)

if uploaded_file:
    st.success(f"✅ File received: **{uploaded_file.name}**")

    if st.button("🚀 Generate Report", use_container_width=True, type="primary"):
        with st.spinner("Reading Excel data..."):
            # Save uploaded file to temp location
            with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp_excel:
                tmp_excel.write(uploaded_file.read())
                excel_path = tmp_excel.name

        try:
            # Step 1: Read Excel
            with st.spinner("Reading well data..."):
                data = read_dmr(excel_path)

            # Show preview of key data
            with st.expander("📋 Data Preview", expanded=True):
                col1, col2, col3 = st.columns(3)
                col1.metric("Well", data.get("well", "—") or "—")
                col2.metric("MD (m)", data.get("md_m", "—") or "—")
                col3.metric("Mud Weight", f"{data.get('mud_weight','—')} sg")

                col4, col5, col6 = st.columns(3)
                col4.metric("E-Stability", f"{data.get('es','—')} V")
                col5.metric("OWR", data.get("owr", "—") or "—")
                col6.metric("Total Losses", f"{data.get('loss_total','—')} m3")

            # Step 2: Generate AI Summary
            with st.spinner("Generating AI Summary..."):
                summary = generate_summary(data)

            st.info(f"🤖 **AI Summary:**\n\n{summary}")

            # Step 3: Build PDF
            with st.spinner("Building PDF report..."):
                with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp_pdf:
                    pdf_path = tmp_pdf.name
                generate_pdf(data, summary, pdf_path)

            # Step 4: Download button
            with open(pdf_path, "rb") as f:
                pdf_bytes = f.read()

            well_name = data.get("well", "Well").replace(" ", "_")
            date_str  = data.get("date", "").replace("/", "-")
            filename  = f"WellReport_AI_{well_name}_{date_str}.pdf"

            st.success("✅ Report generated successfully!")
            st.download_button(
                label="📥 Download PDF Report",
                data=pdf_bytes,
                file_name=filename,
                mime="application/pdf",
                use_container_width=True
            )

        except FileNotFoundError as e:
            st.error(f"❌ File error: {e}")
        except Exception as e:
            st.error(f"❌ Error generating report: {e}")
        finally:
            # Cleanup temp files
            for path in [excel_path, pdf_path if 'pdf_path' in locals() else None]:
                if path and os.path.exists(path):
                    os.remove(path)

# ── FOOTER ────────────────────────────────────────────────────────────────────
st.divider()
st.caption("WellReport AI — Built by Kadri Sidali Noufal | Petroleum Engineer + AI Automation")
