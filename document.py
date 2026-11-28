import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfgen import canvas

# --- BRAND PALETTE ---
NEFEC_DARK_BLUE = colors.HexColor("#003366")  # Primary Deep Navy
NEFEC_BLUE      = colors.HexColor("#0065A4")  # Primary NEFEC Blue
NEFEC_LIGHT_BLUE= colors.HexColor("#62B5E5")  # Light Accent Blue
NEFEC_ACCENT    = colors.HexColor("#EBF5FB")  # Soft Blue Tint background
NEFEC_GRAY      = colors.HexColor("#4A5568")  # Neutral Slate Text
NEFEC_BG_GRAY   = colors.HexColor("#F8FAFC")  # Subtle Card Background

class NumberedCanvas(canvas.Canvas):
    """Two-page layout canvas for dynamic page numbering and running headers/footers."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            super().showPage()
        super().save()

    def draw_header_footer(self, page_count):
        self.saveState()
        
        # Top accent bar
        self.setFillColor(NEFEC_BLUE)
        self.rect(0, 11 * 72 - 8, 8.5 * 72, 8, stroke=0, fill=1)
        
        # Bottom accent bar
        self.setFillColor(NEFEC_DARK_BLUE)
        self.rect(0, 0, 8.5 * 72, 6, stroke=0, fill=1)
        
        # Footer text
        self.setFont("Helvetica", 8)
        self.setFillColor(NEFEC_GRAY)
        self.drawString(36, 18, "North East Florida Educational Consortium — Enterprise Data & Analytics Services")
        
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(8.5 * 72 - 36, 18, page_text)
        
        self.restoreState()


def create_nefec_pdf(filename="power_bi_nefec_b2b_guide.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    
    # Custom Typography
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=NEFEC_DARK_BLUE,
        spaceAfter=4
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=NEFEC_BLUE,
        spaceAfter=12
    )

    h2_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=NEFEC_BLUE,
        spaceBefore=8,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=NEFEC_GRAY
    )

    body_bold = ParagraphStyle(
        'BodyDarkBold',
        parent=body_style,
        fontName='Helvetica-Bold'
    )

    callout_text = ParagraphStyle(
        'CalloutText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=NEFEC_DARK_BLUE
    )

    link_style = ParagraphStyle(
        'LinkText',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=12,
        textColor=NEFEC_BLUE
    )

    story = []

    # =========================================================================
    # PAGE 1: B2B COLLABORATION IN POWER BI SERVICES (GENERAL OVERVIEW)
    # =========================================================================
    
    story.append(Paragraph("Power BI B2B Collaboration Architecture", title_style))
    story.append(Paragraph("A Technical & Strategic Guide for Cross-Organizational Analytics Shared Services", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=NEFEC_BLUE, spaceBefore=0, spaceAfter=10))

    # Overview Card
    overview_html = """
    <b>What is Business-to-Business (B2B) Collaboration in Power BI?</b><br/>
    Microsoft Power BI B2B integration leverages <b>Microsoft Entra External ID (Azure AD B2B)</b> to enable secure, cross-tenant sharing of reports, dashboards, and semantic models. It allows a host organization (Resource Tenant) to grant external guest users access to centralized data assets without requiring those external users to migrate their primary user identities.
    """
    
    t_overview = Table([[Paragraph(overview_html, body_style)]], colWidths=[540])
    t_overview.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), NEFEC_ACCENT),
        ('BOX', (0,0), (-1,-1), 1, NEFEC_LIGHT_BLUE),
        ('PADDING', (0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(t_overview)
    story.append(Spacer(1, 10))

    # Core Pillar Columns (3 Columns)
    story.append(Paragraph("Core Technical Foundations of B2B Sharing", h2_style))
    
    p1 = """<b>1. Guest User Identity</b><br/>
    External users are added as B2B Guest users in the host tenant. The host manages authorization (roles and workspace permissions), while the guest's home tenant retains control over authentication credentials, Multi-Factor Authentication (MFA), and password policies."""

    p2 = """<b>2. Capacity vs. License</b><br/>
    <b>Content Hosting:</b> Content stored in a Premium Capacity (P/F SKU) allows guests to <i>view</i> reports with a free or Pro license.<br/>
    <b>Content Creation:</b> Guests who build, edit, or publish reports <b>must possess a Power BI Pro or PPU license</b>."""

    p3 = """<b>3. Data Security & RLS</b><br/>
    Row-Level Security (RLS) policies apply seamlessly to guest users. Security roles defined in the host semantic model evaluate guest identities (`USERPRINCIPALNAME()`), guaranteeing strict tenant-level or district-level data segregation."""

    col_data = [
        [Paragraph(p1, body_style), Paragraph(p2, body_style), Paragraph(p3, body_style)]
    ]
    
    t_pillars = Table(col_data, colWidths=[173, 173, 173])
    t_pillars.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,0), NEFEC_BG_GRAY),
        ('BACKGROUND', (1,0), (1,0), NEFEC_BG_GRAY),
        ('BACKGROUND', (2,0), (2,0), NEFEC_BG_GRAY),
        ('BOX', (0,0), (0,0), 0.5, NEFEC_LIGHT_BLUE),
        ('BOX', (1,0), (1,0), 0.5, NEFEC_LIGHT_BLUE),
        ('BOX', (2,0), (2,0), 0.5, NEFEC_LIGHT_BLUE),
        ('PADDING', (0,0), (-1,-1), 6),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(t_pillars)
    story.append(Spacer(1, 10))

    # Architecture Comparison Table
    story.append(Paragraph("Cross-Tenant License & Capacity Responsibility Matrix", h2_style))
    
    matrix_data = [
        [
            Paragraph("<b>User Action / Role</b>", body_bold),
            Paragraph("<b>Host Tenant Provides</b>", body_bold),
            Paragraph("<b>Guest Home Tenant Provides</b>", body_bold),
            Paragraph("<b>Required License</b>", body_bold)
        ],
        [
            Paragraph("Read-Only Report Viewer", body_style),
            Paragraph("Power BI Premium Capacity (F64+ / P1+)", body_style),
            Paragraph("Entra ID Identity (Auth)", body_style),
            Paragraph("Free or Pro License", body_style)
        ],
        [
            Paragraph("Self-Service Report Builder", body_style),
            Paragraph("Workspace Access & Semantic Model", body_style),
            Paragraph("Pro / PPU License + Identity", body_style),
            Paragraph("<b>Power BI Pro (Required)</b>", body_style)
        ],
        [
            Paragraph("Data Model / App Administrator", body_style),
            Paragraph("Admin Roles & Premium Capacity", body_style),
            Paragraph("Pro / PPU License + Identity", body_style),
            Paragraph("<b>Power BI Pro (Required)</b>", body_style)
        ]
    ]

    t_matrix = Table(matrix_data, colWidths=[125, 145, 140, 130])
    t_matrix.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), NEFEC_DARK_BLUE),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, NEFEC_BG_GRAY]),
        ('PADDING', (0,0), (-1,-1), 5),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    # Quick fix for text color in table header
    for i in range(4):
        matrix_data[0][i].style.textColor = colors.white
        
    story.append(t_matrix)
    story.append(Spacer(1, 10))

    # General Workflow
    story.append(Paragraph("Standard Implementation Steps for B2B Collaboration", h2_style))
    workflow_steps = [
        "<b>Step 1: Tenant B2B Enablement</b> — Host tenant admin enables 'Invite external users' and B2B sharing in Power BI Admin Portal.",
        "<b>Step 2: Guest Account Provisioning</b> — External users are invited via Microsoft Entra ID or automatic Power BI sharing links.",
        "<b>Step 3: Permission Assignment</b> — Host assigns workspace roles (Viewer, Contributor, Build permissions) to guest accounts.",
        "<b>Step 4: RLS Configuration</b> — User Principal Names (UPNs) are mapped to security tables to enforce strict data filtering."
    ]
    for step in workflow_steps:
        story.append(Paragraph(step, body_style))
        story.append(Spacer(1, 3))

    # =========================================================================
    # PAGE BREAK -> PAGE 2: NEFEC & DISTRICT CFO ACTION PLAN
    # =========================================================================
    story.append(PageBreak())

    story.append(Paragraph("District CFO Action Plan: Building Reports in NEFEC Services", title_style))
    story.append(Paragraph("How Member District CFOs Access NEFEC Premium Capacity to Create Custom Analytics", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=NEFEC_BLUE, spaceBefore=0, spaceAfter=10))

    # Executive Context Callout
    cfo_context = """
    <b>Executive Summary for District CFOs & Financial Leaders:</b><br/>
    NEFEC provides a centralized <b>Power BI Premium Capacity</b>, giving member districts high-performance infrastructure for school finance, enrollment, and operational analytics. 
    While NEFEC hosts the underlying enterprise data models and Premium computing power, <b>CFOs and district analysts who want to author, edit, or publish custom reports</b> within NEFEC workspaces must hold an active <b>Power BI Pro license</b> assigned by their home school district.
    """
    t_cfo = Table([[Paragraph(cfo_context, callout_text)]], colWidths=[540])
    t_cfo.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), NEFEC_ACCENT),
        ('BOX', (0,0), (-1,-1), 1, NEFEC_BLUE),
        ('PADDING', (0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(t_cfo)
    story.append(Spacer(1, 10))

    # Action Plan Sequence
    story.append(Paragraph("3-Step Setup Checklist for District CFOs", h2_style))

    step1_box = """
    <b>1. Acquire a Power BI Pro License (Home District Task)</b><br/>
    • Contact your district IT/Microsoft 365 Administrator to assign a <b>Power BI Pro</b> license to your official district email.<br/>
    • <i>Why?</i> Power BI architecture dictates that self-service creation rights (Build permissions) always require a Pro license attached to the user's home identity, even when working inside an external Premium capacity.
    """

    step2_box = """
    <b>2. Google Workspace Districts — Essential Extra Setup Step</b><br/>
    • If your school district uses <b>Google Workspace / G Suite</b> as its primary email and identity platform, your district IT admin must establish a free <b>Microsoft Entra ID (Azure AD) Unmanaged Tenant</b> or <b>Federated Identity</b> for your domain.<br/>
    • <i>Why?</i> Power BI runs on Microsoft infrastructure. Google-based district accounts need a corresponding Microsoft organizational identity so Microsoft can verify your Pro license when you authenticate into NEFEC's Power BI environment.
    """

    step3_box = """
    <b>3. Access NEFEC Workspace & Connect to Shared Data</b><br/>
    • Accept the NEFEC guest invitation sent to your district email.<br/>
    • Log into <b>app.powerbi.com</b> using your district credentials, switch to the NEFEC tenant context, and open your district's designated workspace to begin authoring reports using NEFEC's curated financial models.
    """

    steps_table_data = [
        [Paragraph(step1_box, body_style)],
        [Paragraph(step2_box, body_style)],
        [Paragraph(step3_box, body_style)]
    ]

    t_steps = Table(steps_table_data, colWidths=[540])
    t_steps.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,0), colors.white),
        ('BACKGROUND', (0,1), (0,1), colors.HexColor("#FFFBEB")), # Alert tint for Google
        ('BACKGROUND', (0,2), (0,2), colors.white),
        ('BOX', (0,0), (0,0), 0.5, NEFEC_LIGHT_BLUE),
        ('BOX', (0,1), (0,1), 1, colors.HexColor("#F59E0B")),     # Amber border for Google step
        ('BOX', (0,2), (0,2), 0.5, NEFEC_LIGHT_BLUE),
        ('PADDING', (0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(t_steps)
    story.append(Spacer(1, 12))

    # Google Workspace Special Focus Callout
    story.append(Paragraph("Special Technical Note for Google-Based School Districts", h2_style))
    google_note = """
    <b>Attention District IT Directors & CFOs on Google Workspace:</b><br/>
    Many Florida school districts utilize Google Workspace for email and cloud tools. To access Power BI services, your users do <b>not</b> need to migrate away from Google. Your IT Administrator simply needs to enable <b>Self-Service Sign-Up for Microsoft 365</b> or set up <b>Google Federation in Microsoft Entra ID</b>. This links your district's `@district.org` Google identity with Microsoft licensing seamlessly.
    """
    t_google = Table([[Paragraph(google_note, body_style)]], colWidths=[540])
    t_google.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), NEFEC_BG_GRAY),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_google)
    story.append(Spacer(1, 12))

    # Official Documentation & Procurement References
    story.append(Paragraph("Official Documentation & Resource Links", h2_style))
    
    ref_intro = "Distribute these official Microsoft reference guides to your district IT team for licensing procurement and identity federation:"
    story.append(Paragraph(ref_intro, body_style))
    story.append(Spacer(1, 6))

    ref_data = [
        [
            Paragraph("<b>Topic / Resource</b>", body_bold),
            Paragraph("<b>Description</b>", body_bold),
            Paragraph("<b>Official Microsoft URL</b>", body_bold)
        ],
        [
            Paragraph("Power BI Pro Licensing", body_style),
            Paragraph("Overview of Power BI Pro features, pricing, and standalone purchasing options for education.", body_style),
            Paragraph('<font color="#0065A4"><u>https://powerbi.microsoft.com/en-us/pricing/</u></font>', link_style)
        ],
        [
            Paragraph("Power BI B2B Distribution", body_style),
            Paragraph("Technical guide on distributing Power BI content to external guest users using Azure AD B2B.", body_style),
            Paragraph('<font color="#0065A4"><u>https://learn.microsoft.com/en-us/power-bi/enterprise/service-admin-shared-procurement-gated-b2b</u></font>', link_style)
        ],
        [
            Paragraph("Google / Entra Identity Setup", body_style),
            Paragraph("Instructions for federating Google Workspace accounts with Microsoft Entra ID for B2B sign-in.", body_style),
            Paragraph('<font color="#0065A4"><u>https://learn.microsoft.com/en-us/entra/external-id/google-federation</u></font>', link_style)
        ]
    ]

    t_ref = Table(ref_data, colWidths=[120, 220, 200])
    t_ref.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), NEFEC_BLUE),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, NEFEC_BG_GRAY]),
        ('PADDING', (0,0), (-1,-1), 5),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    # Quick fix for text color in header
    for i in range(3):
        ref_data[0][i].style.textColor = colors.white

    story.append(t_ref)

    # Build Document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated: {filename}")

if __name__ == "__main__":
    create_nefec_pdf()