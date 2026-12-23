from fastapi import FastAPI

from app.routers import resume

app = FastAPI(
    title="Resume Analyzer",
    description="วิเคราะห์ Resume เทียบกับตำแหน่ง AI & Data Solution Intern",
)
app.include_router(resume.router)
