import pymupdf

MIN_TEXT_LENGTH = 100


class NotPdfError(Exception):
    """ไฟล์ที่ส่งมาไม่ใช่ PDF"""


class UnreadablePdfError(Exception):
    """เป็น PDF แต่อ่านข้อความไม่ได้"""


def extract_text(content: bytes) -> str:
    """ตรวจไฟล์และดึงข้อความจาก PDF"""
    # ดูจากเนื้อไฟล์ เพราะนามสกุลและ Content-Type ผู้ส่งแก้เองได้
    if not content.startswith(b"%PDF-"):
        raise NotPdfError("รองรับเฉพาะไฟล์ PDF เท่านั้น")

    try:
        with pymupdf.open(stream=content, filetype="pdf") as doc:
            if doc.needs_pass:
                raise UnreadablePdfError("ไฟล์ติดรหัสผ่าน กรุณาปลดล็อกแล้วส่งใหม่")
            text = "\n".join(page.get_text() for page in doc).strip()
    except pymupdf.FileDataError:
        raise UnreadablePdfError("เปิดไฟล์ไม่ได้ ไฟล์อาจเสียหาย")

    if len(text) < MIN_TEXT_LENGTH:
        raise UnreadablePdfError(
            "ไม่พบข้อความในไฟล์ อาจเป็นไฟล์สแกน กรุณาส่ง PDF ที่คัดลอกข้อความได้"
        )
    return text
