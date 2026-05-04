import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime

def generate_well_report(csv_file, well_name="Well-001"):
    # Read CSV data
    df = pd.read_csv(csv_file)
    
    # Create PDF
    filename = f"WellReport_{well_name}_{datetime.now().strftime('%Y%m%d')}.pdf"
    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []
    
    # Title
    elements.append(Paragraph(f"Well Report - {well_name}", styles['Title']))
    elements.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    elements.append(Spacer(1, 20))
    
    # Summary stats
    elements.append(Paragraph("Summary Statistics", styles['Heading2']))
    summary_data = [['Parameter', 'Min', 'Max', 'Average']]
    for col in df.select_dtypes(include='number').columns:
        summary_data.append([
            col,
            f"{df[col].min():.2f}",
            f"{df[col].max():.2f}",
            f"{df[col].mean():.2f}"
        ])
    
    table = Table(summary_data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.darkblue),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.lightblue]),
        ('ALIGN', (1,0), (-1,-1), 'CENTER'),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 20))
    
    # Raw data table
    elements.append(Paragraph("Well Data", styles['Heading2']))
    data_table = [list(df.columns)] + df.values.tolist()
    raw_table = Table(data_table)
    raw_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('FONTSIZE', (0,0), (-1,-1), 8),
    ]))
    elements.append(raw_table)
    
    doc.build(elements)
    print(f"✅ Report generated: {filename}")
    return filename

# Example usage
if __name__ == "__main__":
   import io
csv_data = """Depth,Hook_Load,Torque,ROP,Mud_Weight,Status
1000,205,15.2,22.1,10.5,Stable
1050,208,15.8,21.5,10.5,Stable
1100,195,16.1,20.8,10.6,Stable
1150,188,17.5,18.2,10.6,Caution
1200,175,19.2,15.1,10.7,Caution
1250,160,22.8,8.5,10.8,Warning
1300,148,25.1,4.2,10.9,Warning"""

generate_well_report(io.StringIO(csv_data), "HASSI-001")
