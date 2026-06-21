import io
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)


PRIMARY_COLOR = colors.HexColor('#0d6efd')
MUTED_COLOR = colors.HexColor('#6c757d')
LIGHT_BG = colors.HexColor('#f8f9fa')
BORDER_COLOR = colors.HexColor('#dee2e6')

STATUS_COLORS = {
    'Open': colors.HexColor('#0d6efd'),
    'In Progress': colors.HexColor('#0dcaf0'),
    'Resolved': colors.HexColor('#198754'),
    'Closed': colors.HexColor('#6c757d'),
}

PRIORITY_COLORS = {
    'Low': colors.HexColor('#198754'),
    'Medium': colors.HexColor('#ffc107'),
    'High': colors.HexColor('#dc3545'),
}


def _badge_style(bg_color):
    return ParagraphStyle(
        name='Badge',
        fontName='Helvetica-Bold',
        fontSize=9,
        textColor=colors.white,
        backColor=bg_color,
        alignment=TA_LEFT,
        leftIndent=0,
    )


def _badge(text, bg_color):
    p = Paragraph(text, _badge_style(bg_color))
    width = 0.09 * inch * len(text) + 0.22 * inch
    t = Table([[p]], colWidths=[width])
    t.setStyle(TableStyle([
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('BACKGROUND', (0, 0), (-1, -1), bg_color),
    ]))
    t.hAlign = 'LEFT'
    return t


def generate_ticket_pdf(ticket):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=LETTER,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
        leftMargin=0.7 * inch,
        rightMargin=0.7 * inch,
        title=f'Ticket #{ticket.id} - {ticket.title}',
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'TicketTitle', parent=styles['Heading1'],
        fontSize=18, leading=22, textColor=colors.HexColor('#212529'),
        spaceAfter=2,
    )
    meta_style = ParagraphStyle(
        'Meta', parent=styles['Normal'],
        fontSize=9, textColor=MUTED_COLOR, spaceAfter=0,
    )
    section_heading = ParagraphStyle(
        'SectionHeading', parent=styles['Heading2'],
        fontSize=11, textColor=colors.HexColor('#212529'),
        spaceBefore=14, spaceAfter=6,
    )
    body_style = ParagraphStyle(
        'Body', parent=styles['Normal'],
        fontSize=10.5, leading=15, textColor=colors.HexColor('#212529'),
    )
    label_style = ParagraphStyle(
        'Label', parent=styles['Normal'],
        fontSize=8, textColor=MUTED_COLOR, leading=10,
    )
    value_style = ParagraphStyle(
        'Value', parent=styles['Normal'],
        fontSize=10.5, textColor=colors.HexColor('#212529'), leading=13,
    )
    footer_style = ParagraphStyle(
        'Footer', parent=styles['Normal'],
        fontSize=8, textColor=MUTED_COLOR, alignment=TA_RIGHT,
    )

    elements = []
    header_table = Table(
        [[
            Paragraph('<b>SRMS</b> &nbsp;<font size=9 color="#6c757d">Service Request Management System</font>', body_style),
            Paragraph(f'Generated {datetime.now().strftime("%B %d, %Y at %I:%M %p")}', footer_style),
        ]],
        colWidths=[4.2 * inch, 2.1 * inch],
    )
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    elements.append(header_table)
    elements.append(Spacer(1, 8))
    elements.append(HRFlowable(width='100%', thickness=1.2, color=PRIMARY_COLOR))
    elements.append(Spacer(1, 14))

    status_color = STATUS_COLORS.get(ticket.ticket_status, MUTED_COLOR)
    title_row = Table(
        [[
            Paragraph(ticket.title, title_style),
            _badge(ticket.ticket_status.upper(), status_color),
        ]],
        colWidths=[4.7 * inch, 1.6 * inch],
    )
    title_row.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    elements.append(title_row)
    elements.append(Spacer(1, 4))
    elements.append(Paragraph(
        f'Ticket #{ticket.id} &bull; Created {ticket.created_at.strftime("%B %d, %Y at %I:%M %p")}',
        meta_style
    ))
    elements.append(Spacer(1, 16))

    elements.append(Paragraph('DESCRIPTION', section_heading))
    elements.append(HRFlowable(width='100%', thickness=0.6, color=BORDER_COLOR))
    elements.append(Spacer(1, 8))
    description_text = (ticket.description or '').replace('\n', '<br/>')
    elements.append(Paragraph(description_text, body_style))
    elements.append(Spacer(1, 16))
    elements.append(Paragraph('TICKET DETAILS', section_heading))
    elements.append(HRFlowable(width='100%', thickness=0.6, color=BORDER_COLOR))
    elements.append(Spacer(1, 10))

    priority_color = PRIORITY_COLORS.get(ticket.priority, MUTED_COLOR)
    category_name = ticket.category.name if ticket.category else '—'
    assignee_name = ticket.assignee.full_name if ticket.assignee else 'Unassigned'

    details_data = [
        [Paragraph('PRIORITY', label_style), Paragraph('CATEGORY', label_style)],
        [_badge(ticket.priority.upper(), priority_color), Paragraph(category_name, value_style)],
        [Paragraph('SUBMITTED BY', label_style), Paragraph('ASSIGNED TO', label_style)],
        [Paragraph(ticket.creator.full_name, value_style), Paragraph(assignee_name, value_style)],
        [Paragraph('CREATED', label_style), Paragraph('LAST UPDATED', label_style)],
        [
            Paragraph(ticket.created_at.strftime('%B %d, %Y %I:%M %p'), value_style),
            Paragraph(ticket.updated_at.strftime('%B %d, %Y %I:%M %p'), value_style),
        ],
    ]

    details_table = Table(details_data, colWidths=[3.15 * inch, 3.15 * inch])
    details_table.setStyle(TableStyle([
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -2), 10),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    elements.append(details_table)
    elements.append(Spacer(1, 24))

    elements.append(HRFlowable(width='100%', thickness=0.6, color=BORDER_COLOR))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        'This report was generated automatically by SRMS and reflects the ticket state at the time of export.',
        meta_style
    ))

    doc.build(elements)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes