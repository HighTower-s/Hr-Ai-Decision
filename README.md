<p align="center">
  <img src="Docs/logo.svg" alt="โลโก้ Resume Analyzer" width="140">
</p>

<h1 align="center"><img src="Docs/logo.svg" alt="" width="36" align="center"> Resume Analyzer</h1>

<p align="center"><em>Upload a resume, get a score with evidence.</em></p>

<p align="center">
  <img src="https://img.shields.io/github/last-commit/HighTower-s/Hr-Ai-Decision?color=2e2a33" alt="Last commit">
  <img src="https://img.shields.io/badge/Gemini-3.5_Flash_Lite-ffd66b?logo=googlegemini&logoColor=white" alt="Gemini 3.5 Flash Lite">
  <br>
  <img src="https://img.shields.io/badge/python-3.14-3776AB?logo=python&logoColor=white" alt="Python 3.14">
  <img src="https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/Next.js-black?logo=nextdotjs&logoColor=white" alt="Next.js">
  <img src="https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white" alt="Docker">
</p>

วิเคราะห์ Resume (PDF) เทียบกับ JD ตำแหน่ง AI & Data Solution Intern แล้วคืนผลเป็น JSON ที่มีคะแนน เหตุผล และหลักฐาน

![หน้าเว็บแสดงผู้สมัคร 4 คนเรียงตามคะแนน](Docs/web.jpg)

ผู้สมัครทุกคนในภาพเป็นข้อมูลสมมติ

## ทำอะไรได้

- รับ Resume เป็น PDF แล้วให้คะแนน 4 ด้าน พร้อมเหตุผล หลักฐานจาก Resume และสิ่งที่ไม่พบ
- ตรวจว่าหลักฐานที่ LLM อ้างมีอยู่ใน Resume จริง ถ้าไม่พบจะขึ้นคำเตือน
- มีหน้าเว็บสำหรับอัปโหลดหลายไฟล์ เรียงคะแนน กรอง และดาวน์โหลด JSON

## ระบบทำงานอย่างไร

```mermaid
flowchart LR
    A[PDF] --> B[ตรวจไฟล์และดึงข้อความ]
    B --> C[Gemini ให้ระดับ 0-4 พร้อมหลักฐาน]
    C --> D[Python คำนวณคะแนนและตรวจหลักฐาน]
    D --> E[JSON]
```

LLM ให้ได้แค่ระดับ 0-4 ส่วนคะแนนทุกตัวคำนวณใน Python จึงตรวจสอบที่มาของคะแนนได้

| ส่วน | ใช้ |
|---|---|
| API | Python, FastAPI, Pydantic, PyMuPDF |
| LLM | Gemini 3.5 Flash Lite |
| หน้าเว็บ | Next.js, TypeScript |

## วิธีรัน

ต้องมี API key ของ Gemini ขอได้ที่ [Google AI Studio](https://aistudio.google.com/apikey)

สร้างไฟล์ `.env` แล้วใส่ key หลัง `LLM_API_KEY=`

```powershell
Copy-Item .env.example .env
```

### แบบ Docker (แนะนำ)

เปิด Docker Desktop แล้วรัน

```powershell
docker compose up --build -d
```

- หน้าเว็บ: http://localhost:3000
- หน้าทดลอง API: http://localhost:8000/docs

ปิดระบบด้วย `docker compose down`

### แบบไม่ใช้ Docker

ใช้ Python 3.14 และ Node.js 24

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

เปิดหน้าเว็บใน Terminal อีกแท็บ

```powershell
cd web
npm ci
npm run dev
```

## วิธีใช้ API

ส่ง PDF ไปที่ `POST /analyze` ในช่องชื่อ `file`

```powershell
curl.exe -F "file=@samples/partial_match_en.pdf" http://localhost:8000/analyze -o result.json
```

### ตัวอย่างผลลัพธ์

ตัดมาบางส่วน ดูฉบับเต็มได้ที่ [samples/result.json](samples/result.json)

```json
{
  "position": "AI & Data Solution Intern",
  "overall_score": 66.25,
  "match_level": "partial_match",
  "breakdown": [
    {
      "criterion": "skills",
      "level": 3,
      "score": 75.0,
      "weight": 30,
      "weighted_score": 22.5,
      "reason": "มีผลงานรองรับ 3 รายการ คือ Python, prompt engineering และการคิดวิเคราะห์และแก้ไขปัญหา แต่ไม่พบ context engineering",
      "evidence": ["Built a chatbot with Python and the Gemini API."],
      "missing": ["context engineering"]
    }
  ],
  "warnings": []
}
```

### เมื่อเกิดข้อผิดพลาด

| รหัส | สาเหตุ |
|---|---|
| 400 | ไม่ใช่ไฟล์ PDF |
| 422 | ไม่ได้แนบไฟล์ ไฟล์เสีย ติดรหัสผ่าน หรือดึงข้อความไม่ได้ |
| 502 | เรียก LLM ไม่สำเร็จ ระบบลองให้รวมไม่เกิน 3 ครั้งเมื่อ LLM ไม่ว่าง |

## เกณฑ์คะแนน

เป็นเกณฑ์ที่ออกแบบเองจาก JD ไม่ใช่เกณฑ์มาตรฐาน

| ด้าน | น้ำหนัก | ดูอะไร |
|---|---|---|
| ทักษะ (`skills`) | 30 | Python, prompt engineering, context engineering, การคิดวิเคราะห์และแก้ปัญหา |
| ความรู้ (`knowledge`) | 25 | AI automation, data-driven solutions, NLP, machine learning |
| ประสบการณ์ (`experience`) | 30 | ผลงานที่ใช้ API, JSON, automation และ LLM |
| เครื่องมือ (`tools`) | 15 | n8n, SQL, Docker, Cloud |

- คะแนนแต่ละด้าน = ระดับ × 25 × น้ำหนัก ÷ 100
- 75 ขึ้นไปคือ `strong_match`, 50 ถึงต่ำกว่า 75 คือ `partial_match`, ต่ำกว่า 50 คือ `weak_match`
- การศึกษาแสดงเป็นข้อมูลเท่านั้น ไม่คิดคะแนน

## การทดสอบ

test อัตโนมัติใช้ค่าจำลอง ไม่เรียก LLM จริง

```powershell
python -m pytest
npm test --prefix web
```

### ผลประเมินเบื้องต้น

ทดสอบกับ Resume 9 ฉบับ ทั้งแบบสมมติและของจริง ตัวอย่างยังน้อยและผู้พัฒนาทำเฉลยเอง จึงใช้ดูแนวโน้มเท่านั้น

| เทียบกับ | คะแนนต่างเฉลี่ย (เต็ม 100) | ได้ `match_level` ตรงกัน |
|---|---|---|
| เฉลยของผู้พัฒนา | 12.6 | 5 จาก 9 |
| LLM as judge (Claude Opus 5.6) | 13.1 | 7 จาก 9 |

## ข้อจำกัด

- ไม่รองรับไฟล์สแกน เพราะอ่านได้เฉพาะข้อความใน PDF
- คะแนนจาก LLM อาจแกว่งระหว่างรอบ
- บางรอบ LLM ให้ระดับสูงเกินจริง เช่น นับเครื่องมือที่มีแค่ชื่อโดยไม่มีผลงาน ระบบเตือนเมื่อให้ระดับ 4 ทั้งที่ยังมีรายการที่ไม่พบ แต่ไม่ได้แก้คะแนนให้
- ใช้เป็นข้อมูลประกอบ ให้คนตัดสินใจขั้นสุดท้าย ไม่ควรปฏิเสธผู้สมัครอัตโนมัติ
- ข้อความใน Resume ถูกส่งไปยัง Google Gemini ซึ่งเป็นผู้ให้บริการภายนอก
- ไม่มีระบบล็อกอิน จึงเปิดให้เข้าได้จากเครื่องตัวเองเท่านั้น

## แนวทางต่อยอด

ต่อกับ n8n เพื่อรับ Resume จากอีเมลและส่งเข้าระบบอัตโนมัติ
