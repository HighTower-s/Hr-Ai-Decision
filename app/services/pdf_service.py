import pymupdf

MIN_TEXT_LENGTH = 100
MAX_GARBLED_RATIO = 0.2


class NotPdfError(Exception):
    pass


class UnreadablePdfError(Exception):
    pass


def extract_text(content: bytes) -> str:
    # ดูจากเนื้อไฟล์ เพราะนามสกุลและ Content-Type ผู้ส่งแก้เองได้
    if not content.startswith(b"%PDF-"):
        raise NotPdfError("Only PDF files are supported")

    try:
        with pymupdf.open(stream=content, filetype="pdf") as doc:
            if doc.needs_pass:
                raise UnreadablePdfError("The PDF is password-protected. Please unlock it and try again")
            text = "\n".join(page.get_text() for page in doc).strip()
    except pymupdf.FileDataError:
        raise UnreadablePdfError("The PDF could not be opened. It may be damaged")

    # ฟอนต์ใน PDF บางไฟล์ทำให้ตัวอักษรที่ดึงออกมากลายเป็น ? หรือ \ufffd
    garbled = text.count("?") + text.count("\ufffd")
    if len(text) < MIN_TEXT_LENGTH or garbled / len(text) > MAX_GARBLED_RATIO:
        raise UnreadablePdfError(
            "No readable text found. The PDF may be a scan. Please send a PDF with selectable text"
        )
    return text
