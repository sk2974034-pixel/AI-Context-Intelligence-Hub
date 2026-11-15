"""
report_common.py
================
Common utilities, styling rules, typography tokens, and table/figure helpers
for generating the AI Context Intelligence Hub Academic Project Report.
"""

import os
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

# ---------------------------------------------------------------------------
# COLOR PALETTE SPECIFICATION
# ---------------------------------------------------------------------------
COLOR_PRIMARY = RGBColor(15, 23, 42)      # #0F172A - Deep Charcoal / Navy
COLOR_SECONDARY = RGBColor(30, 41, 59)    # #1E293B - Dark Slate
COLOR_ACCENT = RGBColor(14, 116, 144)     # #0E7490 - Deep Cyan / Teal
COLOR_TEXT = RGBColor(30, 41, 59)        # #1E293B - Off-black text
COLOR_MUTED = RGBColor(100, 116, 139)     # #64748B - Muted Slate
COLOR_BORDER = "CBD5E1"                   # #CBD5E1 - Light border
COLOR_HEADER_BG = "1E293B"                # Dark table header background
COLOR_ZEBRA_BG = "F8FAFC"                 # Alternating row background
COLOR_CALLOUT_BG = "F1F5F9"               # Slate callout background
COLOR_CODE_BG = "0F172A"                  # Code block background

def init_document_styles(doc):
    """Initializes document margins, page sizes, and default typography."""
    section = doc.sections[0]
    section.page_width = Inches(8.27)     # A4 Width
    section.page_height = Inches(11.69)   # A4 Height
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

    # Set base Normal style to Times New Roman 12pt, 1.5 spacing
    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Times New Roman'
    style_normal.font.size = Pt(12)
    style_normal.font.color.rgb = COLOR_TEXT
    style_normal.paragraph_format.line_spacing = 1.5
    style_normal.paragraph_format.space_after = Pt(6)
    style_normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

def add_header_footer(doc):
    """Sets up running header and running footer with page numbers."""
    section = doc.sections[0]
    section.different_first_page_header_footer = True

    header = section.header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hrun = hp.add_run("AI Context Intelligence Hub - Academic Project Report")
    hrun.font.name = "Times New Roman"
    hrun.font.size = Pt(8.5)
    hrun.font.italic = True
    hrun.font.color.rgb = COLOR_MUTED

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    frun1 = fp.add_run("Department of Computer Science & Engineering | Page ")
    frun1.font.name = "Times New Roman"
    frun1.font.size = Pt(9)
    frun1.font.color.rgb = COLOR_MUTED

    # Add dynamic PAGE field in Word
    fldSimple = OxmlElement('w:fldSimple')
    fldSimple.set(qn('w:instr'), 'PAGE')
    fp._p.append(fldSimple)

def add_heading_1(doc, text):
    """Adds a Chapter Heading (Heading 1: 16pt Bold, Deep Navy)."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(16)
    run.font.bold = True
    run.font.color.rgb = COLOR_PRIMARY
    return p

def add_heading_2(doc, text):
    """Adds a Major Section Heading (Heading 2: 14pt Bold, Slate)."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run.font.bold = True
    run.font.color.rgb = COLOR_SECONDARY
    return p

def add_heading_3(doc, text):
    """Adds a Subsection Heading (Heading 3: 12pt Bold, Cyan Accent)."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    run.font.bold = True
    run.font.color.rgb = COLOR_ACCENT
    return p

def add_body_p(doc, text, bold_prefix=None, space_after=6):
    """Adds a standard body paragraph with 1.5 line spacing and justified alignment."""
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Times New Roman"
        r_pre.font.size = Pt(12)
        r_pre.font.bold = True
        r_pre.font.color.rgb = COLOR_PRIMARY

    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.font.color.rgb = COLOR_TEXT
    return p

def add_bullet_p(doc, text, bold_title=None):
    """Adds a clean academic bullet list item."""
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    if bold_title:
        r_title = p.add_run(bold_title)
        r_title.font.name = "Times New Roman"
        r_title.font.size = Pt(11.5)
        r_title.font.bold = True
        r_title.font.color.rgb = COLOR_PRIMARY

    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11.5)
    r.font.color.rgb = COLOR_TEXT
    return p

def set_cell_background(cell, hex_color):
    """Sets background shading of a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=120, bottom=120, left=160, right=160):
    """Sets cell internal padding (in dxa)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)

def set_table_borders(table, border_color=COLOR_BORDER):
    """Sets clean horizontal borders and disables vertical gridlines."""
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{border_color}"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="{border_color}"/>'
        f'<w:left w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'<w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def add_table_with_caption(doc, table_num, title, headers, data_rows, col_widths=None):
    """Generates a professional academic table with top caption, dark header, and zebra striping."""
    p_cap = doc.add_paragraph()
    p_cap.paragraph_format.space_before = Pt(12)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    r_cap_lbl = p_cap.add_run(f"Table {table_num}: ")
    r_cap_lbl.font.name = "Times New Roman"
    r_cap_lbl.font.size = Pt(10.5)
    r_cap_lbl.font.bold = True
    r_cap_lbl.font.color.rgb = COLOR_PRIMARY
    
    r_cap_title = p_cap.add_run(title)
    r_cap_title.font.name = "Times New Roman"
    r_cap_title.font.size = Pt(10.5)
    r_cap_title.font.italic = True
    r_cap_title.font.color.rgb = COLOR_TEXT

    table = doc.add_table(rows=len(data_rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)

    # Header Row
    hdr_cells = table.rows[0].cells
    for i, h_text in enumerate(headers):
        hdr_cells[i].text = h_text
        set_cell_background(hdr_cells[i], COLOR_HEADER_BG)
        set_cell_margins(hdr_cells[i], top=140, bottom=140, left=160, right=160)
        hdr_cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        for run in p.runs:
            run.font.name = "Times New Roman"
            run.font.size = Pt(10)
            run.font.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
        if col_widths and i < len(col_widths):
            hdr_cells[i].width = col_widths[i]

    # Data Rows
    for r_idx, row_data in enumerate(data_rows, start=1):
        row_cells = table.rows[r_idx].cells
        bg_hex = COLOR_ZEBRA_BG if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            row_cells[c_idx].text = str(val)
            set_cell_background(row_cells[c_idx], bg_hex)
            set_cell_margins(row_cells[c_idx], top=100, bottom=100, left=140, right=140)
            row_cells[c_idx].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = row_cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            for run in p.runs:
                run.font.name = "Times New Roman"
                run.font.size = Pt(9.5)
                run.font.color.rgb = COLOR_TEXT
            if col_widths and c_idx < len(col_widths):
                row_cells[c_idx].width = col_widths[c_idx]

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(2)
    p_sp.paragraph_format.space_after = Pt(6)
    return table

def add_figure(doc, image_path, fig_num, caption_title, explanation=None, width=Inches(6.2)):
    """Embeds an image figure with centered layout, formal caption, and optional technical explanation."""
    if os.path.exists(image_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(12)
        p_img.paragraph_format.space_after = Pt(4)
        run_img = p_img.add_run()
        run_img.add_picture(image_path, width=width)
    else:
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(12)
        p_img.paragraph_format.space_after = Pt(4)
        run_img = p_img.add_run(f"[FIGURE IMAGE PLACEHOLDER: {os.path.basename(image_path)}]")
        run_img.font.bold = True
        run_img.font.color.rgb = COLOR_MUTED

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True

    r_lbl = p_cap.add_run(f"Figure {fig_num}: ")
    r_lbl.font.name = "Times New Roman"
    r_lbl.font.size = Pt(10)
    r_lbl.font.bold = True
    r_lbl.font.color.rgb = COLOR_PRIMARY

    r_title = p_cap.add_run(caption_title)
    r_title.font.name = "Times New Roman"
    r_title.font.size = Pt(10)
    r_title.font.italic = True
    r_title.font.color.rgb = COLOR_TEXT

    if explanation:
        p_exp = doc.add_paragraph()
        p_exp.paragraph_format.line_spacing = 1.3
        p_exp.paragraph_format.space_after = Pt(8)
        p_exp.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r_exp = p_exp.add_run(explanation)
        r_exp.font.name = "Times New Roman"
        r_exp.font.size = Pt(9.5)
        r_exp.font.color.rgb = COLOR_MUTED

def add_callout(doc, text, title="NOTE / VERIFIED OBSERVATION"):
    """Adds a callout box with a teal left accent bar and slate background."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, COLOR_CALLOUT_BG)
    set_cell_margins(cell, top=140, bottom=140, left=220, right=180)
    
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="none"/>'
        f'<w:left w:val="single" w:sz="24" w:space="0" w:color="0E7490"/>'
        f'<w:bottom w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.2
    
    r_t = p.add_run(f"{title}: ")
    r_t.font.name = "Times New Roman"
    r_t.font.size = Pt(10)
    r_t.font.bold = True
    r_t.font.color.rgb = COLOR_ACCENT
    
    r_body = p.add_run(text)
    r_body.font.name = "Times New Roman"
    r_body.font.size = Pt(10)
    r_body.font.color.rgb = COLOR_TEXT
    
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(2)
    p_after.paragraph_format.space_after = Pt(4)

def add_code_block(doc, code_str, caption=None):
    """Adds a dark code box with monospace font and subtle borders."""
    if caption:
        p_cap = doc.add_paragraph()
        p_cap.paragraph_format.space_before = Pt(8)
        p_cap.paragraph_format.space_after = Pt(2)
        p_cap.paragraph_format.keep_with_next = True
        r_c = p_cap.add_run(f"Code Snippet: {caption}")
        r_c.font.name = "Consolas"
        r_c.font.size = Pt(9.5)
        r_c.font.bold = True
        r_c.font.color.rgb = COLOR_PRIMARY

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, COLOR_CODE_BG)
    set_cell_margins(cell, top=140, bottom=140, left=180, right=180)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.05
    run = p.add_run(code_str)
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(241, 245, 249)
    
    doc.add_paragraph()

def add_algorithm_box(doc, algo_num, title, input_desc, output_desc, steps):
    """Renders a formal academic computer science algorithm box."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, "FAFAFA")
    set_cell_margins(cell, top=140, bottom=140, left=220, right=180)
    
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="12" w:space="0" w:color="0F172A"/>'
        f'<w:left w:val="none"/>'
        f'<w:bottom w:val="single" w:sz="12" w:space="0" w:color="0F172A"/>'
        f'<w:right w:val="none"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.2
    
    r_hdr = p.add_run(f"Algorithm {algo_num}: {title}\n")
    r_hdr.font.name = "Times New Roman"
    r_hdr.font.size = Pt(11)
    r_hdr.font.bold = True
    r_hdr.font.color.rgb = COLOR_PRIMARY
    
    r_in = p.add_run(f"Input: {input_desc}\n")
    r_in.font.name = "Times New Roman"
    r_in.font.size = Pt(10)
    r_in.font.bold = True
    
    r_out = p.add_run(f"Output: {output_desc}\n")
    r_out.font.name = "Times New Roman"
    r_out.font.size = Pt(10)
    r_out.font.bold = True
    
    r_sep = p.add_run("─" * 65 + "\n")
    r_sep.font.name = "Consolas"
    r_sep.font.size = Pt(8)
    r_sep.font.color.rgb = COLOR_MUTED
    
    for s_idx, step in enumerate(steps, start=1):
        r_step_num = p.add_run(f"{s_idx:02d}: ")
        r_step_num.font.name = "Consolas"
        r_step_num.font.size = Pt(9.5)
        r_step_num.font.bold = True
        r_step_num.font.color.rgb = COLOR_ACCENT
        
        r_step_txt = p.add_run(f"{step}\n")
        r_step_txt.font.name = "Times New Roman"
        r_step_txt.font.size = Pt(9.5)
        r_step_txt.font.color.rgb = COLOR_TEXT
        
    doc.add_paragraph()
