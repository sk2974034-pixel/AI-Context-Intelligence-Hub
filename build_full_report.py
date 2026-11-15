"""
build_full_report.py
====================
Main orchestrator that compiles all chapters, preliminary pages, figures,
tables, algorithms, code excerpts, and appendices into:
1. AI_Context_Intelligence_Hub_Project_Report.docx
2. AI_Context_Intelligence_Hub_Project_Report.pdf (via Word COM Automation)
"""

import os
import sys
import subprocess
import time
from pathlib import Path

import docx
from docx import Document

from report_common import init_document_styles, add_header_footer
from report_sections_preliminary import (
    add_title_page, add_certificate_page, add_declaration_page,
    add_acknowledgement_page, add_abstract_page, add_table_of_contents,
    add_lists_of_figures_and_tables, add_list_of_abbreviations
)
from report_sections_ch1_to_ch4 import (
    add_chapter_1, add_chapter_2, add_chapter_3, add_chapter_4
)
from report_sections_ch5_to_ch8 import (
    add_chapter_5, add_chapter_6, add_chapter_7, add_chapter_8
)
from report_sections_ch9_to_ch14 import (
    add_chapter_9, add_chapter_10, add_chapter_11, add_chapter_12,
    add_chapter_13, add_chapter_14
)
from report_sections_appendices import (
    add_references, add_appendices
)

def build_docx(output_path="AI_Context_Intelligence_Hub_Project_Report.docx"):
    print("=" * 70)
    print("BUILDING ACADEMIC PROJECT REPORT FOR AI CONTEXT INTELLIGENCE HUB")
    print("=" * 70)
    start_time = time.time()

    doc = Document()
    init_document_styles(doc)
    add_header_footer(doc)

    print("[1/6] Generating Preliminary Pages (Title, Certificate, Declaration, Abstract, TOC, Lists)...")
    add_title_page(doc)
    add_certificate_page(doc)
    add_declaration_page(doc)
    add_acknowledgement_page(doc)
    add_abstract_page(doc)
    add_table_of_contents(doc)
    add_lists_of_figures_and_tables(doc)
    add_list_of_abbreviations(doc)

    print("[2/6] Generating Chapters 1 to 4 (Introduction, Literature Review, Problem Definition, Requirements)...")
    add_chapter_1(doc)
    add_chapter_2(doc)
    add_chapter_3(doc)
    add_chapter_4(doc)

    print("[3/6] Generating Chapters 5 to 8 (Architecture, Workflows & Math, Database, Implementation)...")
    add_chapter_5(doc)
    add_chapter_6(doc)
    add_chapter_7(doc)
    add_chapter_8(doc)

    print("[4/6] Generating Chapters 9 to 14 (UI Screenshots, Testing, Results, Security, Limitations, Conclusion)...")
    add_chapter_9(doc)
    add_chapter_10(doc)
    add_chapter_11(doc)
    add_chapter_12(doc)
    add_chapter_13(doc)
    add_chapter_14(doc)

    print("[5/6] Generating References and Appendices A through G...")
    add_references(doc)
    add_appendices(doc)

    print(f"Saving compiled Word document to: {output_path} ...")
    doc.save(output_path)
    file_size_kb = os.path.getsize(output_path) / 1024.0
    print(f"-> Successfully generated Word report: {output_path} ({file_size_kb:.1f} KB) in {time.time() - start_time:.2f}s")
    return output_path

def convert_docx_to_pdf(docx_path, pdf_path):
    print("=" * 70)
    print("EXPORTING WORD DOCUMENT TO PDF VIA WORD COM AUTOMATION")
    print("=" * 70)
    docx_abs = str(Path(docx_path).resolve())
    pdf_abs = str(Path(pdf_path).resolve())

    # PowerShell script to automate Word COM
    ps_cmd = (
        f"$word = New-Object -ComObject Word.Application; "
        f"$word.Visible = $false; "
        f"try {{ "
        f"  $doc = $word.Documents.Open('{docx_abs}'); "
        f"  $doc.SaveAs([ref]'{pdf_abs}', [ref]17); "  # 17 is wdFormatPDF
        f"  $doc.Close(); "
        f"  Write-Host 'PDF export completed successfully.'; "
        f"}} catch {{ "
        f"  Write-Error $_; "
        f"}} finally {{ "
        f"  $word.Quit(); "
        f"}}"
    )

    try:
        res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], capture_output=True, text=True, timeout=120)
        print("PowerShell STDOUT:", res.stdout.strip())
        if res.stderr:
            print("PowerShell STDERR:", res.stderr.strip())
        if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 1000:
            pdf_size_kb = os.path.getsize(pdf_path) / 1024.0
            print(f"-> Successfully generated PDF report: {pdf_path} ({pdf_size_kb:.1f} KB)")
            return True
        else:
            print("Warning: PDF was not generated or file is empty.")
            return False
    except Exception as e:
        print(f"Error during PDF conversion: {e}")
        return False

if __name__ == "__main__":
    docx_file = "AI_Context_Intelligence_Hub_Project_Report.docx"
    pdf_file = "AI_Context_Intelligence_Hub_Project_Report.pdf"

    build_docx(docx_file)
    convert_docx_to_pdf(docx_file, pdf_file)
    print("=" * 70)
    print("REPORT GENERATION PIPELINE COMPLETED SUCCESSFULLY!")
    print("=" * 70)
