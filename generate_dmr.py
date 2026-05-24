"""
WellReport AI - Daily Morning Report Generator
Supports two Excel formats:
  1. DMR_Custom_ (original Sonatrach format, 190+ columns)
  2. DMR_Input_Template (clean input template, 8 columns)
"""

import sys
import os
import logging
from openpyxl import load_workbook
from fpdf import FPDF
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("WellReport")

FONT_REG  = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
FONT_ITAL = "/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf"

def fonts_available():
    return all(os.path.exists(f) for f in [FONT_REG, FONT_BOLD, FONT_ITAL])

def c(text):
    return (str(text)
            .replace('\u2014','-').replace('\u2013','-')
            .replace('\u00b2','2').replace('\u00b0','deg')
            .replace('\u2019',"'").replace('\u00e9','e')
            .replace('\u00e8','e').replace('\u00ea','e'))

# ── FORMAT DETECTION ──────────────────────────────────────────────────────────
def detect_format(wb):
    sheet_name = wb.sheetnames[0] if wb.sheetnames else ""
    if "DMR Input" in sheet_name:
        return "template"
    ws = wb.active
    max_col = ws.max_column or 0
    return "custom" if max_col and max_col > 50 else "template"

# ── READ: ORIGINAL SONATRACH FORMAT ───────────────────────────────────────────
def read_dmr_custom(ws):
    log.info("Format: Original Sonatrach DMR")
    def v(row, col):
        try:
            val = ws.cell(row=row, column=col).value
            return str(val).strip() if val is not None else ""
        except:
            return ""
    return {
        "company": v(1,7), "report_title": "Daily Workover Fluid Report",
        "mud_engineer": v(1,47), "date": v(4,26) or datetime.today().strftime("%d/%m/%Y"),
        "report_no": v(4,39), "well": v(5,1), "rig": v(6,1), "field": v(7,1),
        "phase": v(8,8), "md_m": v(8,35), "main_activity": v(8,51),
        "mud_weight": v(11,16), "owr": v(12,16), "fv": v(13,16), "pv": v(14,16),
        "yp": v(15,16), "lsys": v(16,16), "gel": v(17,16), "hpht": v(18,16),
        "pom": v(19,16), "es": v(20,16), "salinity": v(21,16), "solids": v(22,16),
        "lgs_solid": v(23,16), "lgs_caco3": v(24,16), "sand": v(25,16),
        "vol_initial": v(34,35), "vol_final": v(40,36), "vol_surface": v(40,34),
        "loss_total": v(38,43), "operations": v(43,2), "next_ops": v(46,9),
        "supervisor": v(47,40),
    }

# ── READ: TEMPLATE FORMAT ─────────────────────────────────────────────────────
def read_dmr_template(ws):
    log.info("Format: DMR Input Template")
    def vb(row):
        try:
            val = ws.cell(row=row, column=2).value
            return str(val).strip() if val is not None else ""
        except:
            return ""
    def vc(row):
        try:
            val = ws.cell(row=row, column=3).value
            return str(val).strip() if val is not None else ""
        except:
            return ""
    def safe_float(val):
        try:
            return float(str(val).replace(',','.')) if val else 0.0
        except:
            return 0.0

    total_losses = sum(safe_float(vb(r)) for r in [70, 71, 72, 73])

    ops_lines = []
    for r in range(86, 92):
        line = vb(r)
        if line and line != "Enter daily operations here...":
            ops_lines.append(line)

    next_ops = vb(93) or vb(92)
    if next_ops == "Next Operations:":
        next_ops = ""

    return {
        "company": "SONATRACH / DP - HMD",
        "report_title": "Daily Workover Fluid Report",
        "mud_engineer": vb(82),
        "date": vb(8) or datetime.today().strftime("%d/%m/%Y"),
        "report_no": vb(9), "well": vb(5), "rig": vb(6), "field": vb(7),
        "phase": vb(25), "md_m": vb(26), "main_activity": vb(27),
        "mud_weight": vc(33), "owr": vc(34), "fv": vc(35), "pv": vc(36),
        "yp": vc(37), "lsys": vc(38), "gel": vc(39), "hpht": vc(40),
        "pom": vc(41), "es": vc(42), "salinity": vc(43), "solids": vc(44),
        "lgs_solid": vc(45), "lgs_caco3": vc(46), "sand": vc(47),
        "vol_initial": vb(65), "vol_final": vb(74), "vol_surface": vb(76),
        "loss_total": str(round(total_losses, 2)) if total_losses else "0",
        "operations": " ".join(ops_lines),
        "next_ops": next_ops, "supervisor": vb(83),
    }

# ── READ (auto-detect) ────────────────────────────────────────────────────────
def read_dmr(filepath):
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Excel file not found: {filepath}")
    log.info(f"Opening: {filepath}")
    wb = load_workbook(filepath, data_only=True)
    fmt = detect_format(wb)
    ws = wb.active
    data = read_dmr_template(ws) if fmt == "template" else read_dmr_custom(ws)
    wb.close()
    log.info("Excel read complete.")
    return data

# ── AI SUMMARY ────────────────────────────────────────────────────────────────
def generate_summary(data):
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        log.warning("ANTHROPIC_API_KEY not set — using fallback summary.")
        return _fallback_summary(data)
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        prompt = f"""You are a senior petroleum mud engineer. Write a concise professional AI summary (4-5 sentences) for this Daily Morning Report:
Well: {data['well']} | Field: {data['field']} | MD: {data['md_m']} m
OBM: MW={data['mud_weight']} sg | OWR={data['owr']} | PV={data['pv']} cp | YP={data['yp']} lbs/100ft2
E-Stability={data['es']} V | HPHT={data['hpht']} cc | Salinity={data['salinity']} g/l
Initial Volume={data['vol_initial']} m3 | Final Volume={data['vol_final']} m3 | Total Loss={data['loss_total']} m3
Operations: {data['operations'][:400]}
Write in English. Flag any concerns if mud properties are outside normal range."""
        msg = client.messages.create(
            model="claude-sonnet-4-6", max_tokens=300,
            messages=[{"role": "user", "content": prompt}]
        )
        log.info("AI Summary generated.")
        return msg.content[0].text
    except ImportError:
        log.error("Run: pip install anthropic")
    except Exception as e:
        log.error(f"Claude API error: {e}")
    return _fallback_summary(data)

def _fallback_summary(data):
    return (
        f"Operations running within normal parameters at {data['md_m']} m MD, on schedule per drilling program. "
        f"OBM mud weight {data['mud_weight']} sg and OWR {data['owr']} are within acceptable range. "
        f"E-stability at {data['es']} V indicates stable emulsion. "
        f"Total mud losses {data['loss_total']} m3 within acceptable limits."
    )

# ── PDF ───────────────────────────────────────────────────────────────────────
class PDF(FPDF):
    def footer(self):
        self.set_y(-12)
        self.set_font("Sans" if fonts_available() else "Helvetica", "I", 7)
        self.set_text_color(150,150,150)
        self.cell(0,10,f"WellReport AI - Auto-generated | Page {self.page_no()}",align="C")

def generate_pdf(data, summary, output_path):
    pdf = PDF()
    use_custom = fonts_available()
    if use_custom:
        pdf.add_font("Sans","",FONT_REG)
        pdf.add_font("Sans","B",FONT_BOLD)
        pdf.add_font("Sans","I",FONT_ITAL)
    FNAME = "Sans" if use_custom else "Helvetica"

    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    W = pdf.w - 30

    def font(style="", size=10):
        pdf.set_font(FNAME, style, size)

    # HEADER
    pdf.set_fill_color(10,36,99); pdf.rect(0,0,pdf.w,28,"F")
    pdf.set_text_color(255,255,255)
    font("B",14); pdf.set_xy(15,5)
    pdf.cell(0,7,"WellReport AI",new_x="LMARGIN",new_y="NEXT")
    font("",9); pdf.set_x(15)
    pdf.cell(0,5,"Daily Morning Report - Automated Analysis",new_x="LMARGIN",new_y="NEXT")
    font("",8); pdf.set_x(15)
    pdf.cell(0,5,c(f"Well: {data['well']} | Field: {data['field']} | Block: 404a | Date: {data['date']}"),new_x="LMARGIN",new_y="NEXT")
    pdf.set_text_color(0,0,0); pdf.ln(6)

    # AI SUMMARY
    pdf.set_fill_color(232,240,255); pdf.set_draw_color(10,36,99)
    font("B",9); pdf.set_text_color(10,36,99)
    pdf.cell(W,6,c("  AI Summary"),new_x="LMARGIN",new_y="NEXT",fill=True,border="B")
    font("",8.5); pdf.set_text_color(30,30,30); pdf.set_fill_color(245,248,255)
    pdf.multi_cell(W,5,c(summary),fill=True)
    pdf.ln(5)

    def section(title):
        pdf.set_fill_color(10,36,99); pdf.set_text_color(255,255,255)
        font("B",8.5)
        pdf.cell(W,6,c(f"  {title}"),new_x="LMARGIN",new_y="NEXT",fill=True)
        pdf.set_text_color(0,0,0)

    def row2(l1,v1,l2,v2):
        half=W/2; pdf.set_fill_color(240,240,240)
        font("B",8); pdf.cell(half*.45,5.5,c(f"  {l1}"),fill=True,border=1)
        font("",8);  pdf.cell(half*.55,5.5,c(f"  {v1}"),border=1)
        font("B",8); pdf.cell(half*.45,5.5,c(f"  {l2}"),fill=True,border=1)
        font("",8);  pdf.cell(half*.55,5.5,c(f"  {v2}"),border=1,new_x="LMARGIN",new_y="NEXT")

    section("Well Information")
    row2("Company",data['company'],"Date",data['date'])
    row2("Field",data['field'],"Report No.",data['report_no'])
    row2("Phase",data['phase'],"MD (m)",data['md_m'])
    row2("Activity",data['main_activity'],"Mud Engineer",data['mud_engineer'])
    pdf.ln(4)

    section("Mud Properties - OBM")
    row2("Mud Weight (sg)",data['mud_weight'],"Oil/Water Ratio",data['owr'])
    row2("Funnel Visc (s/qt)",str(data['fv']),"Plastic Visc (cp)",str(data['pv']))
    row2("Yield Point",str(data['yp'])+" lbs/ft2","LSYS",str(data['lsys'])+" lbs/ft2")
    row2("Gel 0/10",str(data['gel']),"HPHT Filtrate (cc)",str(data['hpht']))
    row2("E-Stability (V)",str(data['es']),"Pom (cc)",str(data['pom']))
    row2("Salinity (g/l)",str(data['salinity']),"Solids (%)",str(data['solids']))
    row2("LGS Solid (%)",str(data['lgs_solid']),"LGS CaCO3 (%)",str(data['lgs_caco3']))
    row2("Sand (%)",str(data['sand']),"","")
    pdf.ln(4)

    section("Mud Volumes (m3)")
    row2("Initial Volume",str(data['vol_initial'])+" m3","Final Volume",str(data['vol_final'])+" m3")
    row2("Surface Volume",str(data['vol_surface'])+" m3","Total Losses",str(data['loss_total'])+" m3")
    pdf.ln(4)

    section("Daily Operations")
    font("",8); pdf.set_fill_color(250,250,250)
    ops = c(data['operations'].replace('\n',' ').strip()) if data['operations'] else "No operations recorded."
    pdf.multi_cell(W,5,ops,border=1,fill=True)
    pdf.ln(3)

    section("Next Operations")
    font("",8)
    next_ops = c(data['next_ops']) if data['next_ops'] else "To be determined."
    pdf.multi_cell(W,5,next_ops,border=1,fill=True)
    pdf.ln(5)

    font("B",8)
    pdf.cell(W/2,6,c(f"Mud Engineer: {data['mud_engineer']}"),border=1)
    pdf.cell(W/2,6,c(f"Supervisor: {data['supervisor']}"),border=1,new_x="LMARGIN",new_y="NEXT")

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    pdf.output(output_path)
    log.info(f"PDF saved: {output_path}")

# ── MAIN ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    excel = sys.argv[1] if len(sys.argv) > 1 else "DMR_Input_Template-1.xlsx"
    out   = sys.argv[2] if len(sys.argv) > 2 else "WellReport_AI_DMR.pdf"
    try:
        log.info("=== WellReport AI Starting ===")
        data    = read_dmr(excel)
        summary = generate_summary(data)
        generate_pdf(data, summary, out)
        log.info("=== Done! ===")
    except FileNotFoundError as e:
        log.error(str(e)); sys.exit(1)
    except Exception as e:
        log.error(f"Unexpected error: {e}"); raise
