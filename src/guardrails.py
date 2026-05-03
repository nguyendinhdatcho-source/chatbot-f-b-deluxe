import re

# Từ khóa liên quan đến F&B hoặc chào hỏi cơ bản
ALLOWED_KEYWORDS = [
    "thực đơn", "menu", "món", "ăn", "uống", "giá", "tiền", "đặt", "bàn",
    "khuyến mãi", "địa chỉ", "giờ", "mở cửa", "đóng cửa", "chào", "hello",
    "đơn hàng", "order", "ship", "chỗ", "ngon"
]

def check_input_guardrail(user_input: str) -> bool:
    """
    Kiểm tra xem câu hỏi của người dùng có thuộc lĩnh vực F&B không.
    Trong thực tế, có thể dùng LLM để phân loại (LLM as a judge), 
    nhưng để tiết kiệm chi phí và tăng tốc độ, có thể dùng keyword/regex trước.
    """
    # Bỏ qua việc kiểm tra từ khóa để cho phép Bot sử dụng dữ liệu mở (kiến thức chung) của Gemini API.
    # Tất cả các câu hỏi sẽ được truyền thẳng tới LLM.
    return True

def get_guardrail_message() -> str:
    return "Xin lỗi, tôi là trợ lý ảo của Quán Ăn Ngon F&B. Tôi chỉ có thể giúp bạn giải đáp các thông tin về thực đơn, đặt bàn, khuyến mãi và dịch vụ của quán. Bạn muốn hỏi thông tin gì về quán ạ?"
