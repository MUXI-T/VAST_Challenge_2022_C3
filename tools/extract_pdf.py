#!/usr/bin/env python3
"""提取 参考.pdf 的文本内容，查看结构。"""
import subprocess
import sys

# 尝试使用 pypdf
try:
    import pypdf
    print("Using pypdf...")
    reader = pypdf.PdfReader(r"c:\Users\LLL\Desktop\work5(1)\参考.pdf")
    print(f"Total pages: {len(reader.pages)}")
    for i, page in enumerate(reader.pages):
        print(f"\n===== PAGE {i+1} =====")
        text = page.extract_text()
        print(text)
except ImportError:
    print("pypdf not available, trying pdfplumber...")
    try:
        import pdfplumber
        with pdfplumber.open(r"c:\Users\LLL\Desktop\work5(1)\参考.pdf") as pdf:
            for i, page in enumerate(pdf.pages):
                print(f"\n===== PAGE {i+1} =====")
                text = page.extract_text()
                if text:
                    print(text)
    except ImportError:
        print("pdfplumber not available, trying PyPDF2...")
        try:
            import PyPDF2
            with open(r"c:\Users\LLL\Desktop\work5(1)\参考.pdf", 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for i, page in enumerate(reader.pages):
                    print(f"\n===== PAGE {i+1} =====")
                    text = page.extract_text()
                    print(text)
        except ImportError:
            print("PyPDF2 not available, please install one of: pypdf, pdfplumber, PyPDF2")
            sys.exit(1)
