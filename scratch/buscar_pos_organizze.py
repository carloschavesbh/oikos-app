# -*- coding: utf-8 -*-
import os
import sys
import glob
from pypdf import PdfReader

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

pdf_dir = r"c:\Users\carlo\Downloads\Movimentações Organizze"
pdf_files = sorted(glob.glob(os.path.join(pdf_dir, "*.pdf")))

print(f"Lendo {len(pdf_files)} PDFs do Organizze...")
for pdf in pdf_files:
    fname = os.path.basename(pdf)
    reader = PdfReader(pdf)
    text = ""
    for p in reader.pages:
        text += p.extract_text() or ""
    
    # Buscar linhas com termos de interesse
    for line in text.splitlines():
        l_up = line.upper()
        if any(k in l_up for k in ["GRADUACAO", "POS", "FACULDADE", "BV", "CREDISERV", "CLARO", "CEMIG", "COPASA", "WELLHUB", "AUDIBLE", "YOUCINE"]):
            if any(term in l_up for term in ["GRADUAC", "POS-", "POS "]):
                print(f"[{fname}] {line.strip()}")
