# 🍜 Quán Ăn Ngon F&B Chatbot

Đây là dự án trợ lý ảo AI thông minh dành cho nhà hàng/quán ăn, được xây dựng dựa trên sức mạnh của **Google Gemini**, kết hợp với hệ sinh thái **LangChain** và **LangGraph**.

## 🌟 Tính năng nổi bật

- **Tư vấn thông minh (RAG):** Trả lời chính xác các thông tin về thực đơn, giá cả, chính sách, giờ mở cửa dựa trên cơ sở dữ liệu của quán (`data/knowledge_base.txt`).
- **Gọi công cụ tự động (Tool Calling):** 
  - Đặt bàn tự động (`book_table`).
  - Tra cứu trạng thái đơn hàng (`check_order_status`).
- **Kiến thức mở (Open Data):** Tích hợp khả năng trả lời các câu hỏi kiến thức chung đa lĩnh vực từ dữ liệu khổng lồ của Gemini.
- **Lưu trữ ngữ cảnh (Memory):** Ghi nhớ đoạn hội thoại để giao tiếp tự nhiên và mượt mà hơn với người dùng.
- **Giao diện thân thiện:** Tương tác trực tiếp qua giao diện Web UI được xây dựng bằng Streamlit.

## 🛠️ Công nghệ sử dụng

- **Mô hình AI:** Gemini 2.5 Flash (LLM chính), Gemini Embedding 001 (Tạo vector)
- **Backend:** FastAPI (Xử lý API)
- **Frontend:** Streamlit (Giao diện người dùng)
- **AI Framework:** LangChain & LangGraph (Quản lý luồng xử lý và Agent)
- **Cơ sở dữ liệu Vector:** ChromaDB (Lưu trữ và tìm kiếm ngữ nghĩa)
- **Triển khai:** Docker & Docker Compose

## 🚀 Hướng dẫn cài đặt và chạy dự án

### 1. Chuẩn bị môi trường
- Đảm bảo máy tính của bạn đã cài đặt **Docker** và **Docker Compose**.
- Tạo một file `.env` ở thư mục gốc của dự án và điền các API Key cần thiết (File này hiện đã có sẵn trong dự án):
  ```env
  GEMINI_API_KEY=your_gemini_api_key_here
  LANGCHAIN_API_KEY=your_langchain_api_key_here
  LANGCHAIN_TRACING_V2=true
  LANGCHAIN_PROJECT=fnb_chatbot
  ```

### 2. Khởi chạy bằng Docker
Mở terminal tại thư mục dự án và chạy lệnh sau:
```bash
docker-compose up -d --build
```

Lệnh này sẽ tự động tải các dependencies, cài đặt môi trường và khởi động cả Backend lẫn Frontend.

### 3. Truy cập ứng dụng
Sau khi Docker báo chạy thành công, bạn có thể truy cập qua trình duyệt:
- **Giao diện Chatbot (Frontend):** [http://localhost:8501](http://localhost:8501)
- **Backend API Docs (Swagger UI):** [http://localhost:8000/docs](http://localhost:8000/docs)

## 📁 Cấu trúc thư mục

```text
CHATBOT2/
├── data/
│   └── knowledge_base.txt    # Dữ liệu tri thức của quán ăn (RAG)
├── frontend/
│   └── app.py                # Mã nguồn giao diện Streamlit
├── src/
│   ├── graph.py              # Định nghĩa luồng xử lý Agent (LangGraph)
│   ├── guardrails.py         # Kiểm soát nội dung đầu vào/đầu ra
│   ├── main.py               # Khởi tạo FastAPI Server
│   ├── retriever.py          # Xử lý ChromaDB và Embeddings
│   ├── state.py              # Định nghĩa State (Trạng thái) của Graph
│   └── tools.py              # Định nghĩa các công cụ (Đóng order, Đặt bàn...)
├── Dockerfile                # Cấu hình Docker image chung
├── docker-compose.yml        # Cấu hình triển khai đa dịch vụ
├── evaluate.py               # Chạy kiểm thử tự động (LangSmith)
└── requirements.txt          # Danh sách thư viện Python
```

## 👨‍💻 Quá trình phát triển (Dành cho Dev)
- Backend được cấu hình chạy `uvicorn` với cờ `--reload` qua Docker Volumes, cho phép **hot-reload**. 
- Bạn chỉ cần sửa code Python trong thư mục `src/` hoặc `frontend/` và lưu lại (Ctrl+S), hệ thống sẽ tự động cập nhật code mới ngay lập tức mà không cần build lại Docker.
- Chỉ chạy `--build` khi bạn thay đổi file `requirements.txt` hoặc `Dockerfile`.
