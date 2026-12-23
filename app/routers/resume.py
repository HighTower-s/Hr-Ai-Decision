from fastapi import APIRouter, HTTPException, UploadFile

from app.services.pdf_service import NotPdfError, UnreadablePdfError, extract_text

router = APIRouter()


@router.post("/analyze")
def analyze(file: UploadFile):
    try:
        text = extract_text(file.file.read())
    except NotPdfError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except UnreadablePdfError as error:
        raise HTTPException(status_code=422, detail=str(error))

    # ชั่วคราว: คืนข้อความให้ตรวจก่อน จะเปลี่ยนเป็นผลวิเคราะห์ในขั้น 6
    return {"text": text[:500]}
