import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv

# Load biến môi trường (API keys)
load_dotenv()

from src.graph import app_graph
from langchain_core.messages import HumanMessage

app = FastAPI(title="Nhà Hàng Ẩm Thực Việt Deluxe", description="API cho trợ lý ảo Nhà Hàng Ẩm Thực Việt Deluxe")

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatResponse(BaseModel):
    reply: str

@app.get("/static/menu.png")
def get_menu_image():
    file_path = os.path.join("data", "menu.png")
    if os.path.exists(file_path):
        return FileResponse(file_path)
    raise HTTPException(status_code=404, detail="Image not found")

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Welcome to API"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        # Cấu hình thread_id cho memory (để nhớ ngữ cảnh theo session_id)
        config = {"configurable": {"thread_id": request.session_id}}
        
        # Tạo tin nhắn của người dùng
        input_message = HumanMessage(content=request.message)
        
        # Gửi tin nhắn qua LangGraph
        result = app_graph.invoke({"messages": [input_message]}, config)
        
        # Trích xuất câu trả lời cuối cùng từ AI
        last_message = result["messages"][-1]
        
        reply_text = ""
        if isinstance(last_message.content, list):
            for item in last_message.content:
                if isinstance(item, dict) and "text" in item:
                    reply_text += item["text"]
                elif isinstance(item, str):
                    reply_text += item
        else:
            reply_text = str(last_message.content)
            
        return ChatResponse(reply=reply_text)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
