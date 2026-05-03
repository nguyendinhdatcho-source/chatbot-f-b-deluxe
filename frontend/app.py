import streamlit as st
import requests
import uuid
import os
import base64

st.set_page_config(page_title="NEON Chatbot F&B", page_icon="🤖", layout="wide")

# Hàm đọc file ảnh ra base64
def get_image_base64(image_path):
    with open(image_path, "rb") as img_file:
        return base64.b64encode(img_file.read()).decode('utf-8')

try:
    # Lấy đường dẫn tuyệt đối thư mục chứa file app.py
    current_dir = os.path.dirname(os.path.abspath(__file__))
    bot_img_b64 = get_image_base64(os.path.join(current_dir, "bot_image.png"))
    bg_img_b64 = get_image_base64(os.path.join(current_dir, "bg_image.png"))
except Exception as e:
    bot_img_b64 = ""
    bg_img_b64 = ""

# --- CSS CUSTOM: HIGH-TECH & GLASSMORPHISM ---
st.markdown(f"""
<style>
    /* Dark Theme & High-Tech Font */
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Rajdhani:wght@400;600&display=swap');
    
    .stApp {{
        background-image: url("data:image/png;base64,{bg_img_b64}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        color: #e0e0ff;
        font-family: 'Rajdhani', sans-serif;
    }}
    
    /* Làm nền mờ đè lên ảnh background để dễ đọc chữ */
    .stApp > header {{
        background-color: transparent;
    }}
    
    .block-container {{
        background: rgba(5, 5, 15, 0.6);
        backdrop-filter: blur(5px);
        border-radius: 20px;
        padding: 3rem !important;
        margin-top: 2rem;
        box-shadow: 0 0 30px rgba(0, 255, 255, 0.1);
    }}
    
    /* Header Styling */
    h1 {{
        font-family: 'Orbitron', sans-serif;
        color: #00ffff;
        text-transform: uppercase;
        text-shadow: 0 0 10px #00ffff, 0 0 20px #0055ff, 0 0 40px #0055ff;
        letter-spacing: 2px;
        margin-bottom: 0rem;
        padding-top: 20px;
    }}
    
    /* Inline Mini Robot */
    .inline-bot {{
        width: 140px;
        height: 140px;
        background-image: url("data:image/png;base64,{bot_img_b64}");
        background-size: cover;
        background-position: center;
        border-radius: 50%;
        box-shadow: 0 0 20px #00ffff, inset 0 0 15px #ff00ff;
        animation: bob 3s ease-in-out infinite;
        margin: auto;
    }}
    
    @keyframes bob {{
        0% {{ transform: translateY(0px) scale(1); box-shadow: 0 0 20px #00ffff, inset 0 0 15px #ff00ff; }}
        50% {{ transform: translateY(-10px) scale(1.02); box-shadow: 0 0 30px #ff00ff, inset 0 0 20px #00ffff; }}
        100% {{ transform: translateY(0px) scale(1); box-shadow: 0 0 20px #00ffff, inset 0 0 15px #ff00ff; }}
    }}
    
    /* Chat Bubbles High-Tech */
    .stChatMessage {{
        background: rgba(10, 25, 47, 0.7) !important;
        border: 1px solid rgba(0, 255, 255, 0.4);
        border-radius: 12px;
        padding: 15px;
        margin-bottom: 15px;
        backdrop-filter: blur(8px);
        box-shadow: 0 4px 15px rgba(0, 255, 255, 0.15);
        font-size: 1.1rem;
    }}
    
    /* Input Box styling */
    .stChatInputContainer {{
        border: 2px solid #00ffff !important;
        border-radius: 20px !important;
        background: rgba(5, 5, 15, 0.9) !important;
        box-shadow: 0 0 20px rgba(0, 255, 255, 0.4) !important;
    }}
    
    /* Hide some default streamlit stuff */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    
</style>
""", unsafe_allow_html=True)

# Layout Title & Mascot
col1, col2 = st.columns([1, 4])
with col1:
    st.markdown('<div class="inline-bot"></div>', unsafe_allow_html=True)
with col2:
    st.title("F&B Assistant")
    st.markdown("<p style='color: #ff00ff; font-family: Orbitron; font-size: 1.2rem; letter-spacing: 1px; text-shadow: 0 0 10px #ff00ff;'>Hệ Thống Trao Đổi Thông Tin Nhà Hàng</p>", unsafe_allow_html=True)

st.markdown("---")

# URL của Backend FastAPI
BACKEND_URL = os.environ.get("BACKEND_URL", "http://localhost:8000")

# Khởi tạo session_id nếu chưa có
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# Khởi tạo lịch sử chat trên UI
if "messages" not in st.session_state:
    st.session_state.messages = []

# Hiển thị lịch sử chat
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Xử lý input của người dùng
if prompt := st.chat_input("Bạn muốn hỏi gì? (Thực đơn, Đặt bàn, Khuyến mãi...)"):
    # Hiển thị tin nhắn người dùng
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Gọi API backend
    with st.spinner("Đang nạp dữ liệu qua lượng tử..."):
        try:
            response = requests.post(
                f"{BACKEND_URL}/api/chat",
                json={
                    "session_id": st.session_state.session_id,
                    "message": prompt
                }
            )
            
            if response.status_code == 200:
                reply = response.json().get("reply", "Lỗi nạp lượng tử từ server.")
            else:
                reply = f"Lỗi hệ thống: {response.text}"
        except Exception as e:
            reply = f"Mất kết nối Neural Network: {str(e)}"
            
    # Hiển thị câu trả lời
    with st.chat_message("assistant"):
        st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})

import streamlit.components.v1 as components

js_code = """
<script>
try {
    const parentDoc = window.parent.document;
    if (parentDoc && !parentDoc.window_botDragInitialized) {
        parentDoc.window_botDragInitialized = true;
        
        let isDragging = false;
        let startX, startY;
        let currentBot = null;

        parentDoc.addEventListener('mousedown', function(e) {
            let target = e.target;
            let bot = null;
            while (target && target !== parentDoc) {
                if (target.classList && target.classList.contains('inline-bot')) {
                    bot = target;
                    break;
                }
                target = target.parentNode;
            }
            
            if (bot) {
                isDragging = true;
                currentBot = bot;
                startX = e.clientX;
                startY = e.clientY;
                bot.style.animation = 'none';
                bot.style.transition = 'none';
                bot.style.zIndex = '99999';
                bot.style.cursor = 'grabbing';
                bot.style.position = 'relative';
                e.preventDefault();
            }
        });

        parentDoc.addEventListener('mousemove', function(e) {
            if (!isDragging || !currentBot) return;
            const dx = e.clientX - startX;
            const dy = e.clientY - startY;
            currentBot.style.transform = `translate(${dx}px, ${dy}px) scale(1.1)`;
        });

        parentDoc.addEventListener('mouseup', function(e) {
            if (isDragging && currentBot) {
                isDragging = false;
                const botRef = currentBot;
                botRef.style.cursor = 'grab';
                botRef.style.transition = 'transform 0.5s cubic-bezier(0.175, 0.885, 0.32, 1.275)';
                botRef.style.transform = 'translate(0px, 0px) scale(1)';
                
                setTimeout(() => {
                    botRef.style.transition = '';
                    botRef.style.animation = 'bob 3s ease-in-out infinite';
                    botRef.style.zIndex = '';
                }, 500);
                
                currentBot = null;
            }
        });
        
        setInterval(() => {
            const bot = parentDoc.querySelector('.inline-bot');
            if(bot && bot.style.cursor !== 'grab' && bot.style.cursor !== 'grabbing') {
                bot.style.cursor = 'grab';
            }
        }, 1000);
    }
} catch(err) {
    console.error("Bot drag initialization failed:", err);
}
</script>
"""

components.html(js_code, height=0, width=0)
