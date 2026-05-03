from typing import Annotated, Sequence, TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    """
    State lưu trữ lịch sử tin nhắn của Agent.
    - messages: Danh sách tin nhắn (HumanMessage, AIMessage, SystemMessage, ToolMessage)
    - context: Có thể lưu trữ thông tin retrieve được từ RAG hoặc kết quả Guardrails
    """
    messages: Annotated[Sequence[BaseMessage], add_messages]
    is_safe: bool
