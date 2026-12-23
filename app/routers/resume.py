from typing import Annotated

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.schemas import AnalysisResult
from app.services.llm_service import LLMError, analyze_resume
from app.services.pdf_service import NotPdfError, UnreadablePdfError, extract_text
from app.services.scoring import WEIGHTS, build_result

router = APIRouter()

DESCRIPTION = f"""
รับ Resume เป็น PDF แล้ววิเคราะห์เทียบกับ JD ตำแหน่ง AI & Data Solution Intern

LLM ให้ระดับ 0-4 ในแต่ละด้าน แล้ว Python คำนวณคะแนน (ระดับ x 25 แล้วคิดตามน้ำหนัก)

| ด้าน | น้ำหนัก |
|---|---|
| ทักษะ (skills) | {WEIGHTS["skills"]} |
| ความรู้ (knowledge) | {WEIGHTS["knowledge"]} |
| ประสบการณ์ (experience) | {WEIGHTS["experience"]} |
| เครื่องมือ (tools) | {WEIGHTS["tools"]} |

การศึกษา (education) แสดงเป็นข้อมูลเท่านั้น ไม่คิดคะแนน เพราะ JD ไม่ได้กำหนด

| คะแนนรวม | match_level | ความหมาย |
|---|---|---|
| 75 ขึ้นไป | strong_match | ตรงมาก |
| 50 ถึงต่ำกว่า 75 | partial_match | ตรงบางส่วน |
| ต่ำกว่า 50 | weak_match | ยังไม่ตรง |

ข้อความใน Resume จะถูกส่งไปยังผู้ให้บริการ LLM ภายนอก ใช้ผลเป็นข้อมูลประกอบ ให้คนตัดสินใจขั้นสุดท้าย
"""


@router.post(
    "/analyze",
    tags=["Resume"],
    summary="วิเคราะห์ Resume",
    description=DESCRIPTION,
    responses={
        200: {"description": "วิเคราะห์สำเร็จ"},
        400: {"description": "ไฟล์ไม่ใช่ PDF"},
        422: {"description": "ไม่ได้แนบไฟล์ หรือ PDF เสียหาย ติดรหัสผ่าน หรืออ่านข้อความไม่ได้ เช่น ไฟล์สแกน"},
        502: {"description": "เรียก LLM ไม่สำเร็จ หรือ LLM ตอบผิดรูปแบบ"},
    },
)
def analyze(
    file: Annotated[UploadFile, File(description="ไฟล์ Resume แบบ PDF ที่คัดลอกข้อความได้")],
) -> AnalysisResult:
    try:
        text = extract_text(file.file.read())
        llm_result = analyze_resume(text)
    except NotPdfError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except UnreadablePdfError as error:
        raise HTTPException(status_code=422, detail=str(error))
    except LLMError as error:
        raise HTTPException(status_code=502, detail=str(error))

    return build_result(llm_result, text)
