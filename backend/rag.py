"""RAG: store policies ko chunks me todo, embeddings banao, FAISS me rakho."""
from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

DATA_FILE = Path(__file__).parent / "data" / "policies.md"

_vectorstore = None


def get_vectorstore():
    """Pehli dafa banata hai, phir cache se deta hai (startup pe ek baar)."""
    global _vectorstore
    if _vectorstore is None:
        text = DATA_FILE.read_text(encoding="utf-8")
        splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
        chunks = splitter.split_text(text)
        _vectorstore = FAISS.from_texts(
            chunks, GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
        )  # GOOGLE_API_KEY .env se khud uthata hai
    return _vectorstore


def search_policies(query: str, k: int = 3) -> str:
    docs = get_vectorstore().similarity_search(query, k=k)
    return "\n\n".join(d.page_content for d in docs)
