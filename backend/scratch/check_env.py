import fitz

doc = fitz.open()
page = doc.new_page(width=800, height=400)
shape = page.new_shape()
shape.draw_rect(fitz.Rect(50, 50, 250, 150))
shape.finish(fill=fitz.utils.getColor("violet"), color=fitz.utils.getColor("purple"), width=2)
shape.commit()

page.insert_text(fitz.Point(70, 100), "Hello PyMuPDF Color Diagram!", fontsize=14, color=(1, 1, 1))

pix = page.get_pixmap(dpi=150)
pix.save("C:/Users/ABHISHEK/OneDrive/Documents/AI-Career-Councelor/AI-Personal-Career-Counselor/backend/scratch/test_diagram.png")
print("SUCCESS: test_diagram.png created! Size:", pix.width, "x", pix.height)
