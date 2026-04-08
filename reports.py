import pandas as pd
from fpdf import FPDF
import datetime
import os

# Professional Color Palette
REPORT_COLORS = {
    "primary": (30, 41, 59),    # Dark blue-grey
    "secondary": (51, 65, 85),  # Lighter blue-grey
    "accent": (14, 165, 233),   # Bright blue
    "row_bg": (248, 250, 252)   # Very light grey
}

def export_excel(data, filename="REPORTE_ASISTENCIA.xlsx"):
    df = pd.DataFrame(data, columns=["CARNET", "NOMBRE", "FECHA/HORA", "TIPO"])
    writer = pd.ExcelWriter(filename, engine='openpyxl')
    df.to_excel(writer, index=False, sheet_name='Reporte')
    
    # Simple styling using pandas/openpyxl
    workbook = writer.book
    worksheet = writer.sheets['Reporte']
    
    # Broaden columns
    for col in worksheet.columns:
        max_length = 0
        column = col[0].column_letter
        for cell in col:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except: pass
        adjusted_width = (max_length + 2)
        worksheet.column_dimensions[column].width = adjusted_width

    writer.close()
    return filename

class PDFReport(FPDF):
    def header(self):
        # Header Box
        self.set_fill_color(*REPORT_COLORS["primary"])
        self.rect(0, 0, 210, 40, 'F')
        
        self.set_font('Helvetica', 'B', 22)
        self.set_text_color(255, 255, 255)
        self.set_y(10)
        self.cell(0, 15, 'REPORTE DE INGRESO', 0, 1, 'C')
        
        self.set_font('Helvetica', '', 10)
        self.cell(0, 5, f'Generado el: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}', 0, 1, 'C')
        self.ln(15)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, f'Página {self.page_no()}', 0, 0, 'C')

def export_pdf(data, filename="REPORTE_ASISTENCIA.pdf"):
    pdf = PDFReport()
    pdf.add_page()
    
    # Table Header
    headers = ["CARNET", "NOMBRE", "FECHA/HORA", "TIPO"]
    col_widths = [30, 70, 60, 30]
    
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_fill_color(*REPORT_COLORS["secondary"])
    pdf.set_text_color(255, 255, 255)
    
    for i, header in enumerate(headers):
        pdf.cell(col_widths[i], 12, header, border=0, fill=True, align='C')
    pdf.ln()
    
    # Data Rows
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(30, 30, 30)
    
    fill = False
    for row in data:
        if fill:
            pdf.set_fill_color(*REPORT_COLORS["row_bg"])
        else:
            pdf.set_fill_color(255, 255, 255)
            
        # Draw cells
        pdf.cell(col_widths[0], 10, str(row[0]), border='B', fill=True, align='C')
        pdf.cell(col_widths[1], 10, str(row[1]), border='B', fill=True)
        pdf.cell(col_widths[2], 10, str(row[2]), border='B', fill=True, align='C')
        pdf.cell(col_widths[3], 10, str(row[3]), border='B', fill=True, align='C')
        pdf.ln()
        fill = not fill
        
    pdf.output(filename)
    return filename
