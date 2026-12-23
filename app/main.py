import logging

from fastapi import FastAPI

from app.routers import resume

# SDK ของ Gemini บันทึกการลองใหม่ที่ระดับ INFO ซึ่งปกติไม่แสดง
logging.basicConfig(format="%(levelname)s:     %(message)s")
logging.getLogger("google_genai._api_client").setLevel(logging.INFO)

app = FastAPI(
    title="Resume Analyzer",
    description="วิเคราะห์ Resume เทียบกับตำแหน่ง AI & Data Solution Intern",
)
app.include_router(resume.router)
