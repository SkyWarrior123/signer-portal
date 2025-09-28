from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader, PdfWriter
import base64

def _overlay(page_width, page_height, draw_image=None, text=None, x=0, y=0, w=100, h=40, font_path=None):
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=(page_width, page_height))
    if draw_image:
        img = ImageReader(BytesIO(draw_image))
        c.drawImage(img, x, y, width=w, height=h, mask="auto")
    elif text:
        if font_path:
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            pdfmetrics.registerFont(TTFont("SigFont", font_path))
            c.setFont("SigFont", h * 0.7)
        else:
            c.setFont("Helvetica", h * 0.7)
        c.drawString(x, y + h * 0.15, text)
    c.save()
    buf.seek(0)
    return PdfReader(buf)

def stamp(input_pdf: str, output_pdf: str, field: dict, image_data_b64: str | None, typed_text: str | None, font_path: str | None = None):
    r = PdfReader(input_pdf)
    w = PdfWriter()
    for i, page in enumerate(r.pages):
        if i == (field["page"] - 1):
            overlay = _overlay(
                float(page.mediabox.width),
                float(page.mediabox.height),
                draw_image=(base64.b64decode(image_data_b64.split(",")[1]) if image_data_b64 else None),
                text=typed_text,
                x=field["x"],
                y=field["y"],
                w=field["width"],
                h=field["height"],
                font_path=font_path,
            )
            page.merge_page(overlay.pages[0])
        w.add_page(page)
    with open(output_pdf, "wb") as f:
        w.write(f)
    return output_pdf
