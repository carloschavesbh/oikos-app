# -*- coding: utf-8 -*-
import os
from pypdf import PdfReader

pdf_path = r"C:\Users\carlo\Downloads\OIKOS_BACKUP_PRE_REMODELACAO_20261101\documentos_pessoais\Contra Cheque Novembro.pdf"

if os.path.exists(pdf_path):
    print(f"Arquivo encontrado: {pdf_path} ({os.path.getsize(pdf_path)} bytes)")
    reader = PdfReader(pdf_path)
    for i, page in enumerate(reader.pages):
        print(f"--- PÁGINA {i+1} ---")
        print(page.extract_text())
else:
    print(f"Arquivo NÃO encontrado em: {pdf_path}")

