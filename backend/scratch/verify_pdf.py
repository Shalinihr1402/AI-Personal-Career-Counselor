import pymupdf as fitz

pdf_path = r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\docs\AI_Career_Counselor_Architecture.pdf"
doc = fitz.open(pdf_path)
print("PDF Pages:", doc.page_count)
for i, page in enumerate(doc):
    imgs = page.get_images()
    print(f"  Page {i+1}: {len(imgs)} images, rect={page.rect}")
