import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma

# Configuration
DATA_PATH = "data/knowledge_base.txt"
CHROMA_PATH = "chroma_db"

def get_vectorstore():
    # Sử dụng Google Gemini Embeddings
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    
    # Kiểm tra xem file data có mới hơn db không (để tự động cập nhật)
    if os.path.exists(CHROMA_PATH) and os.path.exists(DATA_PATH):
        db_time = os.path.getmtime(CHROMA_PATH)
        txt_time = os.path.getmtime(DATA_PATH)
        
        # Nếu file txt mới được chỉnh sửa, xóa db cũ để tạo lại
        if txt_time > db_time:
            print("Phát hiện dữ liệu mới! Đang xóa ChromaDB cũ...")
            import shutil
            shutil.rmtree(CHROMA_PATH, ignore_errors=True)

    # Kiểm tra xem db đã tồn tại chưa
    if os.path.exists(CHROMA_PATH):
        vectorstore = Chroma(persist_directory=CHROMA_PATH, embedding_function=embeddings)
        # Kiểm tra nếu DB không rỗng thì trả về luôn
        if vectorstore._collection.count() > 0:
            return vectorstore

    # Nếu chưa có, tạo mới
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"Knowledge base file not found at {DATA_PATH}")

    loader = TextLoader(DATA_PATH, encoding='utf-8')
    documents = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", ".", " "]
    )
    docs = text_splitter.split_documents(documents)

    vectorstore = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        persist_directory=CHROMA_PATH
    )
    return vectorstore

def get_retriever():
    vectorstore = get_vectorstore()
    # Lấy top 3 kết quả liên quan nhất
    return vectorstore.as_retriever(search_kwargs={"k": 3})

if __name__ == "__main__":
    # Test khởi tạo retriever
    from dotenv import load_dotenv
    load_dotenv()
    retriever = get_retriever()
    results = retriever.invoke("thực đơn có món gì")
    print(f"Tìm thấy {len(results)} kết quả.")
    for doc in results:
        print("-", doc.page_content)
