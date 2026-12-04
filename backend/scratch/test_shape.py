import pymupdf as fitz
import inspect

doc = fitz.open()
page = doc.new_page()
s = page.new_shape()
print(inspect.signature(s.draw_rect))
print(s.draw_rect.__doc__)
