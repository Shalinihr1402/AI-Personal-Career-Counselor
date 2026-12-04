import os
import sys

docx_path = r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\docs\AI_Career_Counselor_Architecture.docx"
pdf_path = r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\docs\AI_Career_Counselor_Architecture.pdf"
downloads_pdf = r"C:\Users\ABHISHEK\Downloads\AI_Career_Counselor_Architecture.pdf"

print("Checking conversion methods...")

# Method 1: win32com.client
try:
    import win32com.client
    print("win32com available, attempting Word conversion...")
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    doc = word.Documents.Open(docx_path)
    doc.SaveAs(pdf_path, FileFormat=17) # 17 = wdFormatPDF
    doc.Close()
    word.Quit()
    print("Method 1 (Word COM) SUCCESS!")
    sys.exit(0)
except Exception as e:
    print("Method 1 (Word COM) failed:", e)

# Method 2: docx2pdf
try:
    from docx2pdf import convert
    print("docx2pdf available, converting...")
    convert(docx_path, pdf_path)
    print("Method 2 (docx2pdf) SUCCESS!")
    sys.exit(0)
except Exception as e:
    print("Method 2 (docx2pdf) failed:", e)
