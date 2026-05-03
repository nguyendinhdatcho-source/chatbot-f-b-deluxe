from langchain_core.tools import tool
from typing import Optional

# Mock Database for bookings and orders
bookings_db = []
orders_db = {
    "ORD123": {"status": "Đang chuẩn bị", "items": ["1 Cơm Tấm", "1 Trà Đào"]},
    "ORD456": {"status": "Đang giao", "items": ["2 Phở Bò"]},
}

@tool
def book_table(name: str, date_time: str, num_people: int, phone: str) -> str:
    """
    Sử dụng công cụ này để đặt bàn cho khách hàng.
    Yêu cầu cần có: tên khách hàng, ngày giờ đặt, số lượng người, và số điện thoại.
    """
    booking_id = f"BK{len(bookings_db) + 100}"
    bookings_db.append({
        "id": booking_id,
        "name": name,
        "date_time": date_time,
        "num_people": num_people,
        "phone": phone
    })
    return f"Đã đặt bàn thành công cho {name} lúc {date_time} cho {num_people} người. Mã đặt bàn của bạn là {booking_id}."

@tool
def check_order_status(order_id: str) -> str:
    """
    Sử dụng công cụ này để kiểm tra trạng thái đơn hàng.
    Yêu cầu cần có: mã đơn hàng (order_id) ví dụ ORD123.
    """
    order = orders_db.get(order_id.upper())
    if order:
        return f"Đơn hàng {order_id} của bạn có các món: {', '.join(order['items'])}. Trạng thái hiện tại: {order['status']}."
    return f"Xin lỗi, không tìm thấy đơn hàng nào với mã {order_id}. Bạn vui lòng kiểm tra lại mã đơn hàng."

# Danh sách tools để export
tools_list = [book_table, check_order_status]
