"""
LeafTrack-SG – PDF Report Generator
Generates a downloadable diagnostic report using ReportLab.
"""
import os
import base64
import tempfile
from datetime import datetime
from io import BytesIO


def generate_pdf_report(pred_data: dict, output_path: str):
    """
    Generate a PDF diagnostic report from prediction data.

    Args:
        pred_data:    dict containing all prediction results
        output_path:  absolute path to write the PDF
    """
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Image as RLImage,
        Table, TableStyle, HRFlowable,
    )
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # ── Color Palette ─────────────────────────────────────────────────────────
    FOREST_GREEN = colors.HexColor("#153D2B")
    SAGE_GREEN   = colors.HexColor("#A8BFA3")
    CREAM        = colors.HexColor("#F7F6EF")
    OLIVE        = colors.HexColor("#78865C")
    RED          = colors.HexColor("#D32F2F")
    ORANGE       = colors.HexColor("#E65100")
    GREEN        = colors.HexColor("#2E7D32")

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm,
    )

    styles = getSampleStyleSheet()
    story  = []

    # ── Custom Styles ─────────────────────────────────────────────────────────
    title_style = ParagraphStyle(
        "Title", parent=styles["Title"],
        fontSize=24, textColor=FOREST_GREEN,
        spaceAfter=4, alignment=TA_CENTER,
    )
    subtitle_style = ParagraphStyle(
        "Subtitle", parent=styles["Normal"],
        fontSize=11, textColor=OLIVE,
        spaceAfter=10, alignment=TA_CENTER,
    )
    h2_style = ParagraphStyle(
        "H2", parent=styles["Heading2"],
        fontSize=13, textColor=FOREST_GREEN,
        spaceBefore=12, spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "Body", parent=styles["Normal"],
        fontSize=10, leading=16,
        spaceAfter=4,
    )
    bullet_style = ParagraphStyle(
        "Bullet", parent=styles["Normal"],
        fontSize=10, leading=16,
        leftIndent=20, spaceAfter=2,
    )
    disclaimer_style = ParagraphStyle(
        "Disclaimer", parent=styles["Normal"],
        fontSize=8, textColor=colors.grey,
        alignment=TA_CENTER,
    )

    # ── Header ────────────────────────────────────────────────────────────────
    story.append(Paragraph("LeafTrack-SG", title_style))
    story.append(Paragraph(
        "AI-Based Crop Disease Detection & Severity Assessment",
        subtitle_style,
    ))
    story.append(HRFlowable(width="100%", thickness=1,
                             color=FOREST_GREEN, spaceAfter=12))

    # ── Report Metadata ───────────────────────────────────────────────────────
    now = datetime.now().strftime("%B %d, %Y  %H:%M")
    story.append(Paragraph(f"<b>Report Generated:</b> {now}", body_style))
    story.append(Spacer(1, 0.3*cm))

    # ── Images ────────────────────────────────────────────────────────────────
    story.append(Paragraph("Diagnostic Images", h2_style))

    img_cells = []

    # Original image (from base64 or placeholder)
    orig_b64 = pred_data.get("original_image_b64", "")
    overlay_b64 = pred_data.get("overlay_b64", "")
    gradcam_b64 = pred_data.get("gradcam_overlay_b64", "")

    for label, b64_str in [
        ("Original Image", orig_b64),
        ("Infection Overlay", overlay_b64),
        ("Grad-CAM Heatmap", gradcam_b64),
    ]:
        if b64_str:
            try:
                img_bytes = base64.b64decode(b64_str)
                buf = BytesIO(img_bytes)
                rl_img = RLImage(buf, width=5.5*cm, height=5.5*cm)
                img_cells.append([
                    rl_img,
                    Paragraph(f"<b>{label}</b>", body_style),
                ])
            except Exception:
                img_cells.append([
                    Paragraph(f"[{label} unavailable]", body_style),
                    Paragraph("", body_style),
                ])

    if img_cells:
        for cell in img_cells:
            story.append(Table([[cell[0], cell[1]]],
                               colWidths=[6*cm, None]))
            story.append(Spacer(1, 0.3*cm))

    story.append(Spacer(1, 0.3*cm))

    # ── Diagnosis Summary ─────────────────────────────────────────────────────
    story.append(Paragraph("Diagnosis Summary", h2_style))

    is_healthy = pred_data.get("is_healthy", False)
    status_color = GREEN if is_healthy else RED
    status_text  = "HEALTHY" if is_healthy else "DISEASED"

    summary_data = [
        ["Field", "Value"],
        ["Crop", pred_data.get("crop_name", "Unknown")],
        ["Disease", pred_data.get("disease_name", "Unknown")],
        ["Status", status_text],
        ["Confidence", f"{pred_data.get('confidence', 0):.1f}%"],
        ["Infection Area", f"{pred_data.get('infection_percentage', 0):.1f}%"],
        ["Severity", pred_data.get("severity_level", "N/A")],
    ]

    table = Table(summary_data, colWidths=[8*cm, 9*cm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), FOREST_GREEN),
        ("TEXTCOLOR",  (0, 0), (-1, 0), colors.white),
        ("FONTNAME",   (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",   (0, 0), (-1, 0), 11),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [CREAM, colors.white]),
        ("GRID",       (0, 0), (-1, -1), 0.5, SAGE_GREEN),
        ("FONTSIZE",   (0, 1), (-1, -1), 10),
        ("PADDING",    (0, 0), (-1, -1), 8),
    ]))
    story.append(table)
    story.append(Spacer(1, 0.4*cm))

    # ── Severity Assessment ───────────────────────────────────────────────────
    story.append(Paragraph("Severity Assessment", h2_style))
    story.append(Paragraph(
        pred_data.get("severity_description", "No severity data available."),
        body_style,
    ))
    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph(
        f"<i>Disclaimer: {pred_data.get('severity_disclaimer', '')}</i>",
        disclaimer_style,
    ))
    story.append(Spacer(1, 0.3*cm))

    # ── Symptoms ──────────────────────────────────────────────────────────────
    symptoms = pred_data.get("symptoms", "")
    if symptoms:
        story.append(Paragraph("Disease Symptoms", h2_style))
        story.append(Paragraph(symptoms, body_style))
        story.append(Spacer(1, 0.2*cm))

    description = pred_data.get("description", "")
    if description:
        story.append(Paragraph("Disease Description", h2_style))
        story.append(Paragraph(description, body_style))
        story.append(Spacer(1, 0.2*cm))

    # ── Immediate Actions ─────────────────────────────────────────────────────
    actions = pred_data.get("immediate_actions", [])
    if actions:
        story.append(Paragraph("Recommended Immediate Actions", h2_style))
        for action in actions:
            story.append(Paragraph(f"• {action}", bullet_style))
        story.append(Spacer(1, 0.2*cm))

    # ── Prevention ────────────────────────────────────────────────────────────
    prevention = pred_data.get("prevention", [])
    if prevention:
        story.append(Paragraph("Prevention & Long-Term Management", h2_style))
        for tip in prevention:
            story.append(Paragraph(f"• {tip}", bullet_style))
        story.append(Spacer(1, 0.2*cm))

    # ── General Tips ──────────────────────────────────────────────────────────
    tips = pred_data.get("general_tips", [])
    if tips:
        story.append(Paragraph("General Tips", h2_style))
        for tip in tips:
            story.append(Paragraph(f"• {tip}", bullet_style))

    # ── Footer ────────────────────────────────────────────────────────────────
    story.append(Spacer(1, 0.6*cm))
    story.append(HRFlowable(width="100%", thickness=0.5,
                             color=SAGE_GREEN, spaceAfter=6))
    story.append(Paragraph(
        "This report is generated by LeafTrack-SG AI System. "
        "It is intended as a decision-support tool only. "
        "Always consult a certified agronomist for critical crop management decisions.",
        disclaimer_style,
    ))

    # ── Build PDF ─────────────────────────────────────────────────────────────
    doc.build(story)
    print(f"[Report] PDF saved to {output_path}")


def generate_full_pdf_report(pred_data: dict, form_data: dict, output_path: str):
    """
    Generate a PROFESSIONAL agricultural disease assessment PDF report
    that combines AI prediction results with farmer/farm form data.

    Args:
        pred_data:  dict from the AI prediction pipeline (/api/predict)
        form_data:  dict from the multi-step report form
        output_path: path to write the PDF
    """
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Image as RLImage,
        Table, TableStyle, HRFlowable, PageBreak,
    )
    from reportlab.lib.enums import TA_CENTER, TA_LEFT

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # ── Colors ────────────────────────────────────────────────────────────────
    FOREST = colors.HexColor("#153D2B")
    SAGE   = colors.HexColor("#A8BFA3")
    CREAM  = colors.HexColor("#F7F6EF")
    OLIVE  = colors.HexColor("#78865C")
    WHITE  = colors.white
    RED    = colors.HexColor("#C62828")
    GREEN  = colors.HexColor("#2E7D32")
    ORANGE = colors.HexColor("#E65100")

    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        rightMargin=1.8*cm, leftMargin=1.8*cm,
        topMargin=1.8*cm, bottomMargin=1.8*cm,
    )
    styles = getSampleStyleSheet()
    story = []

    # ── Custom Styles ─────────────────────────────────────────────────────────
    title_s = ParagraphStyle("T", parent=styles["Title"], fontSize=22,
                             textColor=FOREST, alignment=TA_CENTER, spaceAfter=2)
    sub_s   = ParagraphStyle("S", parent=styles["Normal"], fontSize=10,
                             textColor=OLIVE, alignment=TA_CENTER, spaceAfter=8)
    h2_s    = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=12,
                             textColor=FOREST, spaceBefore=10, spaceAfter=4)
    body_s  = ParagraphStyle("B", parent=styles["Normal"], fontSize=9.5,
                             leading=14, spaceAfter=3)
    small_s = ParagraphStyle("SM", parent=styles["Normal"], fontSize=8,
                             textColor=colors.grey, alignment=TA_CENTER)
    bullet_s= ParagraphStyle("BU", parent=styles["Normal"], fontSize=9.5,
                             leading=14, leftIndent=16, spaceAfter=1)

    now_str = datetime.now().strftime("%B %d, %Y at %H:%M")
    report_id = os.path.basename(output_path).replace("report_","").replace(".pdf","")

    # ═══════════════════════════════════════════════════════════════════════════
    # HEADER — Logo + Report ID + Date
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("🌿 LeafTrack-SG", title_s))
    story.append(Paragraph("AI-Based Crop Disease Detection &amp; Severity Assessment System", sub_s))
    story.append(HRFlowable(width="100%", thickness=1.5, color=FOREST, spaceAfter=6))

    # Report metadata bar
    meta_data = [
        [Paragraph(f"<b>Report ID:</b> {report_id}", body_s),
         Paragraph(f"<b>Date:</b> {now_str}", body_s)],
    ]
    meta_table = Table(meta_data, colWidths=[9*cm, 9*cm])
    meta_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), CREAM),
        ("BOX", (0,0), (-1,-1), 0.5, SAGE),
        ("PADDING", (0,0), (-1,-1), 6),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 0.4*cm))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 1 — Farmer & Farm Information
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("Farmer &amp; Farm Information", h2_s))

    farmer_name  = form_data.get("farmer_name", "—")
    farm_loc     = form_data.get("farm_location", "—")
    email        = form_data.get("email", "—")
    language     = form_data.get("language", "English")
    crop         = form_data.get("crop_name", pred_data.get("crop_name", "—"))
    planting_dt  = form_data.get("planting_date", "—")
    farm_size    = form_data.get("farm_size", "—")
    growth_stage = form_data.get("growth_stage", "—")

    farm_info = [
        ["Field", "Value"],
        ["Farmer Name", farmer_name],
        ["Farm Location", farm_loc],
        ["Email Address", email],
        ["Preferred Language", language],
        ["Main Crop", crop],
        ["Planting Date", planting_dt],
        ["Farm Size", farm_size],
        ["Growth Stage", growth_stage],
    ]
    t1 = Table(farm_info, colWidths=[6*cm, 12*cm])
    t1.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), FOREST),
        ("TEXTCOLOR", (0,0), (-1,0), WHITE),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,0), 10),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [CREAM, WHITE]),
        ("GRID", (0,0), (-1,-1), 0.5, SAGE),
        ("FONTSIZE", (0,1), (-1,-1), 9.5),
        ("PADDING", (0,0), (-1,-1), 6),
    ]))
    story.append(t1)
    story.append(Spacer(1, 0.3*cm))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 2 — Fungicide Protection Status
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("Fungicide Protection Status", h2_s))

    fungicide_used   = form_data.get("fungicide_used", "Not specified")
    fungicide_product= form_data.get("fungicide_product", "—")

    fung_info = [
        ["Field", "Value"],
        ["Fungicide Applied", fungicide_used],
        ["Product Name", fungicide_product],
    ]
    t2 = Table(fung_info, colWidths=[6*cm, 12*cm])
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), FOREST),
        ("TEXTCOLOR", (0,0), (-1,0), WHITE),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,0), 10),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [CREAM, WHITE]),
        ("GRID", (0,0), (-1,-1), 0.5, SAGE),
        ("FONTSIZE", (0,1), (-1,-1), 9.5),
        ("PADDING", (0,0), (-1,-1), 6),
    ]))
    story.append(t2)
    story.append(Spacer(1, 0.3*cm))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 3 — Observed Symptoms
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("Observed Symptoms (Farmer Report)", h2_s))

    symptoms_list = form_data.get("symptoms", [])
    addl_desc     = form_data.get("additional_description", "")

    if symptoms_list:
        for s in symptoms_list:
            story.append(Paragraph(f"• {s}", bullet_s))
    else:
        story.append(Paragraph("No specific symptoms selected by farmer.", body_s))

    if addl_desc:
        story.append(Spacer(1, 0.15*cm))
        story.append(Paragraph(f"<b>Additional Description:</b> {addl_desc}", body_s))

    story.append(Spacer(1, 0.3*cm))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 4 — AI Disease Detection Results
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(PageBreak())
    story.append(Paragraph("AI Disease Detection Results", h2_s))

    is_healthy  = pred_data.get("is_healthy", False)
    crop_name   = pred_data.get("leaf_name", pred_data.get("crop_name", "—"))
    disease     = pred_data.get("disease_name", "—")
    confidence  = pred_data.get("confidence", 0)
    inf_pct     = pred_data.get("infection_percentage", 0)
    sev_level   = pred_data.get("severity_level", "N/A")
    sev_color   = pred_data.get("severity_color", "#9E9E9E")

    status_text  = "HEALTHY" if is_healthy else "DISEASED"
    status_color = GREEN if is_healthy else RED

    ai_results = [
        ["Parameter", "Result"],
        ["Detected Plant", crop_name],
        ["Disease Name", disease],
        ["Health Status", status_text],
        ["Model Confidence", f"{confidence:.1f}%"],
        ["Infected Leaf Area", f"{inf_pct:.1f}%"],
        ["Severity Level", sev_level],
    ]
    t3 = Table(ai_results, colWidths=[6*cm, 12*cm])
    t3.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), FOREST),
        ("TEXTCOLOR", (0,0), (-1,0), WHITE),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,0), 10),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [CREAM, WHITE]),
        ("GRID", (0,0), (-1,-1), 0.5, SAGE),
        ("FONTSIZE", (0,1), (-1,-1), 9.5),
        ("PADDING", (0,0), (-1,-1), 6),
        # Highlight status row
        ("TEXTCOLOR", (1,3), (1,3), status_color),
        ("FONTNAME", (1,3), (1,3), "Helvetica-Bold"),
    ]))
    story.append(t3)
    story.append(Spacer(1, 0.3*cm))

    # Severity description
    sev_desc = pred_data.get("severity_description", "")
    if sev_desc:
        story.append(Paragraph("<b>Severity Assessment:</b> " + sev_desc, body_s))
        story.append(Spacer(1, 0.1*cm))

    sev_disc = pred_data.get("severity_disclaimer", "")
    if sev_disc:
        story.append(Paragraph(f"<i>{sev_disc}</i>", small_s))
    story.append(Spacer(1, 0.3*cm))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 5 — Diagnostic Images
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("Diagnostic Visualizations", h2_s))

    images_data = [
        ("Uploaded Leaf Image", pred_data.get("original_image_b64", "")),
        ("Infection Overlay", pred_data.get("overlay_b64", "")),
        ("Grad-CAM Heatmap", pred_data.get("gradcam_overlay_b64", pred_data.get("gradcam_b64", ""))),
    ]

    img_row = []
    for label, b64_str in images_data:
        if b64_str:
            try:
                img_bytes = base64.b64decode(b64_str)
                buf = BytesIO(img_bytes)
                rl_img = RLImage(buf, width=5*cm, height=5*cm)
                img_row.append([rl_img, Paragraph(f"<b>{label}</b>", small_s)])
            except:
                img_row.append([Paragraph(f"[{label}]", small_s), Paragraph("", small_s)])
        else:
            img_row.append([Paragraph(f"[{label} unavailable]", small_s), Paragraph("", small_s)])

    if img_row:
        img_table = Table([img_row], colWidths=[6*cm, 6*cm, 6*cm])
        img_table.setStyle(TableStyle([
            ("ALIGN", (0,0), (-1,-1), "CENTER"),
            ("VALIGN", (0,0), (-1,-1), "TOP"),
            ("PADDING", (0,0), (-1,-1), 4),
        ]))
        story.append(img_table)

    story.append(Spacer(1, 0.4*cm))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 6 — Disease Information & Recommendations
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(PageBreak())
    story.append(Paragraph("Disease Information &amp; Recommendations", h2_s))

    # Symptoms from AI
    ai_symptoms = pred_data.get("symptoms", "")
    if ai_symptoms:
        story.append(Paragraph("<b>Disease Symptoms:</b>", body_s))
        story.append(Paragraph(ai_symptoms, body_s))
        story.append(Spacer(1, 0.15*cm))

    # Description
    desc = pred_data.get("description", "")
    if desc:
        story.append(Paragraph("<b>About This Disease:</b>", body_s))
        story.append(Paragraph(desc, body_s))
        story.append(Spacer(1, 0.2*cm))

    # Immediate Actions
    actions = pred_data.get("immediate_actions", [])
    if actions:
        story.append(Paragraph("<b>Immediate Protection Measures:</b>", body_s))
        for a in actions:
            story.append(Paragraph(f"• {a}", bullet_s))
        story.append(Spacer(1, 0.15*cm))

    # Prevention
    prevention = pred_data.get("prevention", [])
    if prevention:
        story.append(Paragraph("<b>Treatment &amp; Prevention:</b>", body_s))
        for p in prevention:
            story.append(Paragraph(f"• {p}", bullet_s))
        story.append(Spacer(1, 0.15*cm))

    # Organic Options
    organic = pred_data.get("organic_options", "")
    if organic:
        story.append(Paragraph("<b>Organic &amp; Biological Control:</b>", body_s))
        story.append(Paragraph(organic, body_s))
        story.append(Spacer(1, 0.15*cm))

    # What to Avoid
    avoid = pred_data.get("what_to_avoid", [])
    if avoid:
        story.append(Paragraph("<b>What to Avoid:</b>", body_s))
        for a in avoid:
            story.append(Paragraph(f"• {a}", bullet_s))
        story.append(Spacer(1, 0.15*cm))

    # Severity-Based Actions
    sev_actions = pred_data.get("severity_actions", [])
    if sev_actions:
        sev_lbl = pred_data.get("severity_level", "")
        story.append(Paragraph(f"<b>Actions for {sev_lbl} Severity:</b>", body_s))
        for a in sev_actions:
            story.append(Paragraph(f"• {a}", bullet_s))
        story.append(Spacer(1, 0.15*cm))

    # Field Management
    fm = pred_data.get("field_management", {})
    if fm:
        story.append(Paragraph("<b>Field Management:</b>", body_s))
        for label, key in [("Watering", "watering"), ("Soil", "soil"),
                            ("Fertilization", "fertilizer"), ("Field Hygiene", "hygiene")]:
            val = fm.get(key, "")
            if val:
                story.append(Paragraph(f"<i>{label}:</i> {val}", bullet_s))
        story.append(Spacer(1, 0.15*cm))

    # Fungicide Guide
    fg = pred_data.get("fungicide_guide", {})
    if fg:
        story.append(Paragraph("<b>Fungicide / Treatment Guide:</b>", body_s))
        note = fg.get("note", "")
        if note:
            story.append(Paragraph(f"<i>Note: {note}</i>", bullet_s))
        options = fg.get("options", [])
        if options:
            fg_tdata = [["Product", "Type", "Timing"]]
            for o in options:
                fg_tdata.append([o.get("product",""), o.get("type",""), o.get("timing","")])
            fg_table = Table(fg_tdata, colWidths=[5*cm, 4*cm, 9*cm])
            fg_table.setStyle(TableStyle([
                ("BACKGROUND", (0,0), (-1,0), FOREST),
                ("TEXTCOLOR",  (0,0), (-1,0), WHITE),
                ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
                ("FONTSIZE",   (0,0), (-1,-1), 8),
                ("ROWBACKGROUNDS", (0,1), (-1,-1), [CREAM, WHITE]),
                ("GRID",       (0,0), (-1,-1), 0.5, SAGE),
                ("PADDING",    (0,0), (-1,-1), 5),
                ("VALIGN",     (0,0), (-1,-1), "TOP"),
            ]))
            story.append(fg_table)
        story.append(Spacer(1, 0.15*cm))

    # Protect Healthy Plants
    protect = pred_data.get("protect_healthy", [])
    if protect and not pred_data.get("is_healthy"):
        story.append(Paragraph("<b>Protecting Healthy Plants from Infection:</b>", body_s))
        for p in protect:
            story.append(Paragraph(f"• {p}", bullet_s))
        story.append(Spacer(1, 0.15*cm))

    # Farmer Advisory
    advisory = pred_data.get("farmer_advisory", "")
    if advisory:
        story.append(Paragraph("<b>Farmer Advisory:</b>", body_s))
        story.append(Paragraph(advisory, body_s))
        story.append(Spacer(1, 0.2*cm))

    # General Tips
    tips = pred_data.get("general_tips", [])
    if tips:
        story.append(Paragraph("<b>Future Care &amp; Monitoring:</b>", body_s))
        for t in tips:
            story.append(Paragraph(f"• {t}", bullet_s))

    # ═══════════════════════════════════════════════════════════════════════════
    # FOOTER — Disclaimer
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(Spacer(1, 0.6*cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=SAGE, spaceAfter=6))
    story.append(Paragraph(
        "This report is generated by LeafTrack-SG AI System — an AI-based decision-support tool "
        "for educational and research purposes. AI predictions are based on image analysis and "
        "may not always be accurate. Always consult a certified agronomist or plant pathologist "
        "for critical crop management decisions.",
        small_s,
    ))

    doc.build(story)
    print(f"[Report] Full PDF report saved to {output_path}")
