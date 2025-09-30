from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Frame
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import io
from datetime import datetime
from models import JobCard
from typing import BinaryIO

def generate_pdf(job_card: JobCard) -> bytes:
    """Generate PDF for a job card"""
    
    # Create a BytesIO buffer to hold the PDF
    buffer = io.BytesIO()
    
    # Create the PDF document
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=0.5*inch,
        leftMargin=0.5*inch,
        topMargin=0.5*inch,
        bottomMargin=0.5*inch
    )
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=12,
        alignment=TA_CENTER,
        textColor=colors.black
    )
    
    header_style = ParagraphStyle(
        'HeaderStyle',
        parent=styles['Normal'],
        fontSize=12,
        spaceAfter=6,
        alignment=TA_LEFT,
        textColor=colors.black
    )
    
    normal_style = ParagraphStyle(
        'NormalStyle',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=4,
        alignment=TA_LEFT
    )
    
    # Build the PDF content
    content = []
    
    # Header with company info
    header_data = [
        [Paragraph("<b>Kashica</b>", title_style), "", Paragraph("020 27355689, kashica@gmail.com", normal_style)]
    ]
    
    header_table = Table(header_data, colWidths=[2*inch, 2*inch, 2.5*inch])
    header_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
    ]))
    
    content.append(header_table)
    content.append(Spacer(1, 12))
    
    # Basic information section
    basic_info_data = [
        [f"W.O. No.: {job_card.wo_number}", f"Date: {job_card.date.strftime('%d/%m/%Y')}"],
        [f"Name: {job_card.customer_name}", ""],
        [f"Contact Person: {job_card.contact_person}", f"Contact No.: {job_card.contact_no}"],
        [f"Job Name / File Name: {job_card.job_name}", ""]
    ]
    
    basic_table = Table(basic_info_data, colWidths=[3.5*inch, 3*inch])
    basic_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BACKGROUND', (0, 0), (-1, -1), colors.white),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    
    content.append(basic_table)
    content.append(Spacer(1, 12))
    
    # Job specifications section
    specs_data = [
        [f"Final Qty.: {job_card.final_qty}", f"GSM: {job_card.gsm}", f"Paper Type: {job_card.paper_type}"],
        [f"Paper Size: {job_card.paper_size}", f"Final Cut Size: {job_card.final_cut_size}", ""],
        [f"Paper Required: {job_card.paper_required}", f"Westage: {job_card.westage}", ""],
        [f"No. of Colours: {job_card.no_of_colours}", f"Impression: {job_card.impression}", ""],
        [f"Sample Given: {job_card.sample_given}", f"Date of Delivery: {job_card.date_of_delivery.strftime('%d/%m/%Y')}", ""]
    ]
    
    specs_table = Table(specs_data, colWidths=[2.2*inch, 2.2*inch, 2.1*inch])
    specs_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BACKGROUND', (0, 0), (-1, -1), colors.white),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    
    content.append(specs_table)
    content.append(Spacer(1, 12))
    
    # Processing options
    processing_options = job_card.get_processing_options()
    processing_text = "Processing Options: " + (", ".join(processing_options) if processing_options else "None")
    
    content.append(Paragraph(processing_text, normal_style))
    content.append(Spacer(1, 6))
    
    # Imposition options
    imposition_options = job_card.get_imposition_options()
    imposition_text = "Imposition: " + (", ".join(imposition_options) if imposition_options else "None")
    
    content.append(Paragraph(imposition_text, normal_style))
    content.append(Spacer(1, 12))
    
    # Plate and Binding info
    if job_card.plate:
        content.append(Paragraph(f"Plate: {job_card.plate}", normal_style))
    if job_card.binding:
        content.append(Paragraph(f"Binding: {job_card.binding}", normal_style))
    
    content.append(Spacer(1, 12))
    
    # Remarks
    if job_card.remarks:
        content.append(Paragraph(f"<b>Remarks:</b>", header_style))
        content.append(Paragraph(job_card.remarks, normal_style))
        content.append(Spacer(1, 12))
    
    # Job Details Table
    if job_card.job_details:
        content.append(Paragraph("<b>Job Details</b>", header_style))
        content.append(Spacer(1, 6))
        
        # Create job details table
        job_details_data = [["Job Details", "Qty.", "Rate", "Payment"]]
        
        total_payment = 0
        for detail in job_card.job_details:
            job_details_data.append([
                detail['description'],
                str(detail['qty']),
                f"₹ {detail['rate']:.2f}",
                f"₹ {detail['payment']:.2f}"
            ])
            total_payment += detail['payment']
        
        # Add total row
        job_details_data.append(["", "", "<b>Total:</b>", f"<b>₹ {total_payment:.2f}</b>"])
        
        job_details_table = Table(job_details_data, colWidths=[3*inch, 1*inch, 1.2*inch, 1.3*inch])
        job_details_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ('ALIGN', (2, 0), (-1, -1), 'RIGHT'),
            ('ALIGN', (3, 0), (-1, -1), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, 0), (3, 0), colors.grey),
            ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (3, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (3, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        
        content.append(job_details_table)
    
    content.append(Spacer(1, 24))
    
    # Footer section
    footer_data = [
        ["Customer's Sign", "Prepared By", "P T O"]
    ]
    
    footer_table = Table(footer_data, colWidths=[2.2*inch, 2.2*inch, 2.1*inch])
    footer_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, 0), 'LEFT'),
        ('ALIGN', (1, 0), (1, 0), 'CENTER'),
        ('ALIGN', (2, 0), (2, 0), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 20),
    ]))
    
    content.append(footer_table)
    
    # Contact information footer
    content.append(Spacer(1, 12))
    contact_text = "For any Instructions or Job Status please call :- 9730066538 / 7588320113"
    content.append(Paragraph(contact_text, ParagraphStyle(
        'ContactStyle',
        parent=styles['Normal'],
        fontSize=9,
        alignment=TA_CENTER,
        textColor=colors.grey
    )))
    
    # Build the PDF
    try:
        doc.build(content)
        buffer.seek(0)
        return buffer.getvalue()
    except Exception as e:
        print(f"Error generating PDF: {e}")
        # Return empty buffer if error
        buffer.seek(0)
        return buffer.getvalue()
    finally:
        buffer.close()

def save_pdf_to_file(job_card: JobCard, filename: str) -> bool:
    """Save PDF to a file"""
    try:
        pdf_content = generate_pdf(job_card)
        with open(filename, 'wb') as f:
            f.write(pdf_content)
        return True
    except Exception as e:
        print(f"Error saving PDF to file: {e}")
        return False
