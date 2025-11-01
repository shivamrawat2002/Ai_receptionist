import os
import json
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import CharacterTextSplitter

def build_vector_db():
    os.makedirs("data", exist_ok=True)
    file_path = "data/blackcoffer_complete_research.json"
    if not os.path.exists(file_path):
        print("❌ Data file not found. Run crawl_blackcoffer.py first.")
        return

    with open(file_path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    texts = [item["content"] for item in raw if item["content"].strip()]
    splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    docs = splitter.create_documents(texts)

    embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
    db = Chroma.from_documents(docs, embeddings, persist_directory="data/chroma_db")
    db.persist()
    print("✅ Knowledge base built successfully!")

if __name__ == "__main__":
    build_vector_db()
