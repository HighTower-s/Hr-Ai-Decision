from typing import Annotated

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.pdf_service import NotPdfError, UnreadablePdfError, extract_text

router = APIRouter()


@router.post(
    "/analyze",
    tags=["Resume"],
    summary="วิเคราะห์ Resume",
    description="รับ Resume เป็น PDF แล้วดึงข้อความออกมา ตอนนี้คืนข้อความ 500 ตัวแรก ยังไม่มีการให้คะแนน",
    responses={
        200: {"description": "อ่านไฟล์สำเร็จ"},
        400: {"description": "ไฟล์ไม่ใช่ PDF"},
        422: {"description": "ไม่ได้แนบไฟล์ หรือ PDF เสียหาย ติดรหัสผ่าน หรือไม่มีข้อความ เช่น ไฟล์สแกน"},
    },
)
def analyze(
    file: Annotated[UploadFile, File(description="ไฟล์ Resume แบบ PDF ที่คัดลอกข้อความได้")],
):
    try:
        text = extract_text(file.file.read())
    except NotPdfError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except UnreadablePdfError as error:
        raise HTTPException(status_code=422, detail=str(error))

    # ชั่วคราว: คืนข้อความให้ตรวจก่อน จะเปลี่ยนเป็นผลวิเคราะห์ในขั้น 6
    return {"text": text[:500]}
