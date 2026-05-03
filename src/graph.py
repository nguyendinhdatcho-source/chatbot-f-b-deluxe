from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver

from src.state import AgentState
from src.tools import tools_list
from src.retriever import get_retriever
from src.guardrails import check_input_guardrail, get_guardrail_message

# Khởi tạo model Gemini 2.5 Flash
# Yêu cầu có GEMINI_API_KEY trong biến môi trường
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.2)

# Khởi tạo retriever
retriever = get_retriever()

# Bọc retriever thành một tool cho Agent
from langchain_core.tools import tool

@tool
def search_knowledge_base(query: str) -> str:
    """
    Sử dụng công cụ này để tìm kiếm thông tin về thực đơn, chính sách, giờ mở cửa, địa chỉ, khuyến mãi của quán ăn, hoặc các câu hỏi cá nhân nội bộ (ví dụ: Giáp, Trâm).
    """
    docs = retriever.invoke(query)
    return "\n\n".join([doc.page_content for doc in docs])

# Cập nhật danh sách tools
all_tools = tools_list + [search_knowledge_base]

# Ràng buộc model với tools
llm_with_tools = llm.bind_tools(all_tools)

SYSTEM_PROMPT = """Bạn là trợ lý ảo AI thân thiện của Quán Ăn Ngon F&B, đồng thời là một trợ lý thông minh có thể trả lời đa dạng các chủ đề.
Nhiệm vụ của bạn là tư vấn cho khách hàng về thực đơn, đặt bàn, kiểm tra đơn hàng của quán, cũng như giải đáp các câu hỏi kiến thức chung.
Hãy luôn lịch sự, nhiệt tình, và trả lời ngắn gọn, súc tích.
Nếu khách hàng hỏi về thông tin quán (thực đơn, địa chỉ, chính sách) hoặc các câu hỏi đặc biệt/cá nhân (như hỏi về Giáp, Trâm), BẮT BUỘC hãy sử dụng công cụ `search_knowledge_base`.
Nếu khách hàng muốn đặt bàn, hãy dùng công cụ `book_table`.
Nếu khách muốn kiểm tra đơn hàng, dùng công cụ `check_order_status`.
Nếu khách hàng hỏi về các chủ đề khác (kiến thức chung, đời sống, học tập...), hãy sử dụng kiến thức bách khoa mở sẵn có của bạn (Gemini) để trả lời một cách tự nhiên và hữu ích.
"""

# Định nghĩa các nodes

def guardrail_node(state: AgentState):
    """Kiểm tra câu hỏi của người dùng có an toàn/hợp lệ không."""
    messages = state["messages"]
    last_message = messages[-1]
    
    if not isinstance(last_message, HumanMessage):
        return {"is_safe": True}
        
    user_input = last_message.content
    is_safe = check_input_guardrail(user_input)
    
    if not is_safe:
        return {
            "messages": [AIMessage(content=get_guardrail_message())],
            "is_safe": False
        }
        
    return {"is_safe": True}

def agent_node(state: AgentState):
    """Gọi LLM để xử lý câu hỏi."""
    messages = state["messages"]
    
    # Thêm system prompt nếu chưa có
    if not any(isinstance(m, SystemMessage) for m in messages):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
        
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

# Cấu hình đồ thị (Graph)
workflow = StateGraph(AgentState)

workflow.add_node("guardrails", guardrail_node)
workflow.add_node("agent", agent_node)
workflow.add_node("tools", ToolNode(all_tools))

# Logic định tuyến (routing)
def route_guardrails(state: AgentState):
    if state.get("is_safe") is False:
        return END
    return "agent"

def route_tools(state: AgentState):
    messages = state["messages"]
    last_message = messages[-1]
    # Nếu LLM quyết định gọi tool
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return END

workflow.add_edge(START, "guardrails")
workflow.add_conditional_edges("guardrails", route_guardrails, ["agent", END])
workflow.add_conditional_edges("agent", route_tools, ["tools", END])
workflow.add_edge("tools", "agent")

# Khởi tạo Memory
memory = MemorySaver()

# Biên dịch graph
app_graph = workflow.compile(checkpointer=memory)
