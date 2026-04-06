from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.database import Base, engine
from app.api.chat import router as chat_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="GPT Chat API",
    description="Mock GPT 채팅 API + 대화 저장",
    version="1.0.0"
)

# API 라우터
app.include_router(chat_router, prefix="/chat", tags=["chat"])

# HTML 템플릿 설정
templates = Jinja2Templates(directory="templates")


@app.get("/")
def root():
    return {"message": "GPT Chat API Server Running"}


# 채팅 페이지
@app.get("/chat-page", response_class=HTMLResponse)
def chat_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="chat.html",
        context={}
    )