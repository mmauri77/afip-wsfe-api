# src/pdf_generator.py
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from io import BytesIO
import datetime as dt

def generate_ticket_pdf(ticket_data: dict, cuit: str) -> bytes:
    """Genera PDF del ticket de factura electrónica"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2*cm)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], alignment=1)
    
    story = []
    
    # Título
    story.append(Paragraph("FACTURA ELECTRÓNICA", title_style))
    story.append(Spacer(1, 0.5*cm))
    
    # Datos del emisor
    emisor_data = [
        ["CUIT:", cuit],
        ["Punto de Venta:", str(ticket_data.get('pto_vta', ''))],
        ["Tipo de Comprobante:", f"{ticket_data.get('cbte_tipo', '')} - Factura B"],
    ]
    
    emisor_table = Table(emisor_data, colWidths=[4*cm, 6*cm])
    emisor_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(emisor_table)
    story.append(Spacer(1, 0.5*cm))
    
    # Datos del comprobante
    comprobante_data = [
        ["Número:", str(ticket_data.get('numero', ''))],
        ["Fecha:", dt.datetime.now().strftime('%d/%m/%Y')],
        ["CAE:", str(ticket_data.get('cae', ''))],
        ["Vencimiento CAE:", ticket_data.get('vencimiento', '')],
        ["Resultado:", ticket_data.get('resultado', '')],
    ]
    
    if ticket_data.get('modo') == 'testing':
        comprobante_data.append(["MODO:", "TESTING - NO VÁLIDO"])
    
    comprobante_table = Table(comprobante_data, colWidths=[4*cm, 6*cm])
    comprobante_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightblue),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(comprobante_table)
    story.append(Spacer(1, 1*cm))
    
    # Nota de testing si aplica
    if ticket_data.get('modo') == 'testing':
        warning_style = ParagraphStyle('Warning', parent=styles['Normal'], 
                                     textColor=colors.red, alignment=1, fontSize=12)
        story.append(Paragraph("⚠️ COMPROBANTE DE PRUEBA - NO VÁLIDO FISCALMENTE ⚠️", warning_style))
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()