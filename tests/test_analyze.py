import pymupdf
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

RESUME_TEXT = "Built a chatbot with Python and Gemini API. " * 20


def make_pdf(text="", **save_options):
    """สร้าง PDF 1 หน้าในหน่วยความจำ"""
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_textbox(page.rect, text)
    return doc.tobytes(**save_options)


def send(content):
    # ทุกไฟล์ใช้ชื่อและชนิดเป็น PDF เพื่อพิสูจน์ว่าเราตรวจจากเนื้อไฟล์
    return client.post("/analyze", files={"file": ("resume.pdf", content, "application/pdf")})


def test_normal_pdf_returns_first_500_characters():
    response = send(make_pdf(RESUME_TEXT))

    assert response.status_code == 200
    text = response.json()["text"]
    assert text.startswith("Built a chatbot with Python")
    assert len(text) == 500


LOCKED_PDF = make_pdf(
    RESUME_TEXT, encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="test", owner_pw="test"
)


@pytest.mark.parametrize(
    "content, status, message",
    [
        (b"just a text file", 400, "รองรับเฉพาะไฟล์ PDF เท่านั้น"),
        (b"%PDF-", 422, "เปิดไฟล์ไม่ได้ ไฟล์อาจเสียหาย"),
        (LOCKED_PDF, 422, "ไฟล์ติดรหัสผ่าน กรุณาปลดล็อกแล้วส่งใหม่"),
        (
            make_pdf(),
            422,
            "ไม่พบข้อความในไฟล์ อาจเป็นไฟล์สแกน กรุณาส่ง PDF ที่คัดลอกข้อความได้",
        ),
    ],
    ids=["fake-pdf", "damaged", "password", "no-text"],
)
def test_bad_file_is_rejected(content, status, message):
    response = send(content)

    assert response.status_code == status
    assert response.json() == {"detail": message}
