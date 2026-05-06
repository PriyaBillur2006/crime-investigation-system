from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib import colors
from datetime import datetime
import io
from app.db import get_db_connection, get_cursor

def generate_fir_pdf(fir_id):
    """
    Generate FIR report PDF
    Returns: BytesIO object containing PDF
    """
    # Fetch FIR and related data
    conn = get_db_connection()
    cursor = get_cursor(conn)
    
    # Get FIR details
    cursor.execute('''
        SELECT f.*, p.full_name as police_name, p.email as police_email, p.phone as police_phone,
               c.title, c.description, c.location, c.lat, c.lng, c.incident_time,
               cat.name as category_name, u.full_name as complainant_name, u.email as complainant_email,
               u.phone as complainant_phone, a.full_name as authority_name
        FROM firs f
        JOIN complaints c ON f.complaint_id = c.id
        JOIN categories cat ON c.category_id = cat.id
        JOIN users p ON f.police_id = p.id
        LEFT JOIN users u ON c.user_id = u.id
        LEFT JOIN users a ON f.approved_by_authority = a.id
        WHERE f.id = %s
    ''', (fir_id,))
    
    fir_data = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if not fir_data:
        return None
    
    # Create PDF buffer
    pdf_buffer = io.BytesIO()
    doc = SimpleDocTemplate(pdf_buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    # Define styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=0.3*inch,
        alignment=1  # Center alignment
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#333333'),
        spaceAfter=0.1*inch,
        spaceBefore=0.2*inch
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=0.1*inch
    )
    
    # Build PDF content
    content = []
    
    # Header
    content.append(Paragraph("FIRST INFORMATION REPORT (FIR)", title_style))
    content.append(Spacer(1, 0.2*inch))
    
    # FIR Number and Date
    header_data = [
        ['FIR Number:', f"FIR-{fir_data['id']}"],
        ['Date Filed:', fir_data['filed_at']],
        ['Status:', 'Filed' if fir_data['approved_by_authority'] else 'Pending Authority Approval']
    ]
    header_table = Table(header_data, colWidths=[1.5*inch, 3.5*inch])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8E8E8')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    content.append(header_table)
    content.append(Spacer(1, 0.2*inch))
    
    # Complaint Details
    content.append(Paragraph("COMPLAINT DETAILS", heading_style))
    complaint_data = [
        ['Title:', fir_data['title']],
        ['Category:', fir_data['category_name']],
        ['Description:', fir_data['description'][:200] + '...' if len(fir_data['description']) > 200 else fir_data['description']],
        ['Location:', fir_data['location']],
        ['Incident Time:', fir_data['incident_time'] or 'Not specified'],
        ['Coordinates:', f"Lat: {fir_data['lat']}, Lng: {fir_data['lng']}"]
    ]
    complaint_table = Table(complaint_data, colWidths=[1.5*inch, 4.5*inch])
    complaint_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8E8E8')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('WRAP', (1, 0), (1, -1), 1)
    ]))
    content.append(complaint_table)
    content.append(Spacer(1, 0.2*inch))
    
    # FIR Details
    content.append(Paragraph("FIR DETAILS", heading_style))
    fir_details_data = [
        ['Applicable Section:', fir_data['section_act']],
        ['Description:', fir_data['description'][:200] + '...' if len(fir_data['description']) > 200 else fir_data['description']]
    ]
    fir_table = Table(fir_details_data, colWidths=[1.5*inch, 4.5*inch])
    fir_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8E8E8')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('WRAP', (1, 0), (1, -1), 1)
    ]))
    content.append(fir_table)
    content.append(Spacer(1, 0.2*inch))
    
    # Complainant Information
    content.append(Paragraph("COMPLAINANT INFORMATION", heading_style))
    complainant_data = [
        ['Name:', fir_data['complainant_name'] or 'Anonymous'],
        ['Email:', fir_data['complainant_email'] or 'Not provided'],
        ['Phone:', fir_data['complainant_phone'] or 'Not provided']
    ]
    complainant_table = Table(complainant_data, colWidths=[1.5*inch, 4.5*inch])
    complainant_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8E8E8')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    content.append(complainant_table)
    content.append(Spacer(1, 0.2*inch))
    
    # Investigating Officer
    content.append(Paragraph("INVESTIGATING OFFICER", heading_style))
    officer_data = [
        ['Name:', fir_data['police_name']],
        ['Email:', fir_data['police_email']],
        ['Phone:', fir_data['police_phone']]
    ]
    officer_table = Table(officer_data, colWidths=[1.5*inch, 4.5*inch])
    officer_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8E8E8')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    content.append(officer_table)
    
    if fir_data['approved_by_authority']:
        content.append(Spacer(1, 0.2*inch))
        content.append(Paragraph("AUTHORITY APPROVAL", heading_style))
        authority_data = [
            ['Approved By:', fir_data['authority_name']],
            ['Approval Date:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
        ]
        authority_table = Table(authority_data, colWidths=[1.5*inch, 4.5*inch])
        authority_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8E8E8')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        content.append(authority_table)
    
    # Footer
    content.append(Spacer(1, 0.3*inch))
    content.append(Paragraph(
        f"Document Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br/>This is an official document of the Crime Investigation System.",
        ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=colors.grey, alignment=1)
    ))
    
    # Build PDF
    doc.build(content)
    pdf_buffer.seek(0)
    return pdf_buffer

def get_fir_filename(fir_id):
    """Generate a filename for FIR PDF"""
    return f"FIR_{fir_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
