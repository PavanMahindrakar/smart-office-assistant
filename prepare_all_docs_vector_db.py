import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

DOCS_FOLDER = "./data"
PERSIST_DIR = "./chroma_db"

os.makedirs(PERSIST_DIR, exist_ok=True)

# Split text into chunks
text_splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)

# Use a sentence-transformers model for embeddings
embedding = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

all_texts = []
metadatas = []

for filename in sorted(os.listdir(DOCS_FOLDER)):
    if filename.endswith(".txt"):
        filepath = os.path.join(DOCS_FOLDER, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()
        chunks = text_splitter.split_text(text)
        print(f"📄 {filename}: {len(chunks)} chunks created.")
        all_texts.extend(chunks)
        metadatas.extend([{"source": filename}] * len(chunks))

# Create or load Chroma vector database
vectorstore = Chroma.from_texts(
    texts=all_texts,
    embedding=embedding,
    metadatas=metadatas,
    persist_directory=PERSIST_DIR
)

vectorstore.persist()
print("✅ Combined vector database created at './chroma_db'")
