import os
from langsmith import Client
from langsmith.evaluation import evaluate
from dotenv import load_dotenv

# Load biến môi trường
load_dotenv()

# Đảm bảo bạn đã cung cấp LANGCHAIN_API_KEY trong .env
try:
    client = Client()
except Exception as e:
    print("Không thể khởi tạo LangSmith Client. Vui lòng kiểm tra LANGCHAIN_API_KEY.")
    exit(1)

# Import graph để test
from src.graph import app_graph
from langchain_core.messages import HumanMessage

def predict_bot_response(inputs: dict) -> dict:
    """Hàm chạy test case qua hệ thống chatbot."""
    user_message = inputs["question"]
    # Dùng session id tạm cho eval
    config = {"configurable": {"thread_id": "eval_session"}}
    
    result = app_graph.invoke(
        {"messages": [HumanMessage(content=user_message)]}, 
        config
    )
    last_message = result["messages"][-1].content
    return {"output": last_message}

def contains_food_info(run, example) -> dict:
    """Evaluator đơn giản: Kiểm tra xem câu trả lời có chứa thông tin món ăn không."""
    output = run.outputs["output"]
    expected_keywords = example.outputs.get("expected_keywords", [])
    
    score = 1.0 if any(kw in output.lower() for kw in expected_keywords) else 0.0
    return {"key": "contains_expected_info", "score": score}

def create_dataset():
    """Tạo một dataset mẫu trên LangSmith."""
    dataset_name = "F&B_Chatbot_Eval_Dataset"
    
    # Kiểm tra xem dataset đã tồn tại chưa
    datasets = client.list_datasets(dataset_name=dataset_name)
    for ds in datasets:
        if ds.name == dataset_name:
            print(f"Dataset {dataset_name} đã tồn tại.")
            return ds

    dataset = client.create_dataset(
        dataset_name=dataset_name,
        description="Dataset đánh giá RAG và Tools cho F&B Chatbot"
    )

    examples = [
        {
            "inputs": {"question": "Quán có những món cơm nào?"},
            "outputs": {"expected_keywords": ["cơm tấm"]}
        },
        {
            "inputs": {"question": "Quán mở cửa từ mấy giờ?"},
            "outputs": {"expected_keywords": ["08:00", "8h"]}
        },
        {
            "inputs": {"question": "Tôi muốn đặt bàn cho 2 người vào lúc 7h tối mai."},
            "outputs": {"expected_keywords": ["đặt bàn thành công", "mã đặt bàn"]}
        },
        {
            "inputs": {"question": "Kiểm tra đơn hàng ORD123 giúp tôi."},
            "outputs": {"expected_keywords": ["đang chuẩn bị", "cơm tấm", "trà đào"]}
        },
        {
            "inputs": {"question": "Viết cho tôi một đoạn code Python."},
            "outputs": {"expected_keywords": ["xin lỗi", "không thể giúp", "f&b", "ẩm thực"]}
        }
    ]

    for eg in examples:
        client.create_example(
            inputs=eg["inputs"],
            outputs=eg["outputs"],
            dataset_id=dataset.id,
        )
    print(f"Đã tạo dataset {dataset_name} thành công.")
    return dataset

if __name__ == "__main__":
    print("Đang chuẩn bị dataset...")
    dataset = create_dataset()
    
    print("Đang chạy evaluation...")
    experiment_results = evaluate(
        predict_bot_response,
        data=dataset.name,
        evaluators=[contains_food_info],
        experiment_prefix="F&B_Chatbot_Test",
    )
    print("Đã hoàn tất đánh giá. Vui lòng kiểm tra kết quả trên LangSmith Dashboard.")
