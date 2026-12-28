from dataclasses import dataclass

import pymupdf

pymupdf.TOOLS.mupdf_display_errors(False)


class PdfError(ValueError):
    pass


@dataclass
class Page:
    number: int
    text: str


def open_pdf(data):
    if not data:
        raise PdfError("The file is empty.")
    if b"%PDF" not in data[:1024]:
        raise PdfError("The file is not a PDF.")
    try:
        document = pymupdf.open(stream=data, filetype="pdf")
    except Exception as error:
        raise PdfError("The PDF is damaged and cannot be opened.") from error
    if document.needs_pass:
        raise PdfError("The PDF is password protected.")
    if document.page_count == 0:
        raise PdfError("The PDF has no pages.")
    return document


def extract_pages(data):
    document = open_pdf(data)
    try:
        pages = [Page(index + 1, page.get_text("text", sort=False)) for index, page in enumerate(document)]
    except Exception as error:
        raise PdfError("Text could not be read from this PDF.") from error
    finally:
        document.close()
    if not any(page.text.strip() for page in pages):
        raise PdfError("The PDF has no readable text. It is probably a scan, which needs OCR first.")
    return pages


def render_page(path, number, zoom=1.4):
    document = open_pdf(path.read_bytes())
    try:
        return document[number - 1].get_pixmap(matrix=pymupdf.Matrix(zoom, zoom)).tobytes("png")
    finally:
        document.close()
