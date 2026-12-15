
from pathlib import Path

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS


BASE_DIR = Path(__file__).resolve().parents[1]
FAISS_PATH = BASE_DIR / "faiss_index"


# Load the embedding model once and reuse it
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


def create_vector_store(chunks):

    if not chunks:
        raise ValueError("No document chunks were provided.")

    # Step 1: Extract text from chunks
    texts = [chunk["text"] for chunk in chunks]

    # Step 2: Preserve document metadata
    metadatas = [
        {
            "source": chunk["source"],
            "page": chunk["page"]
        }
        for chunk in chunks
    ]

    # Step 3: Create FAISS index
    vector_store = FAISS.from_texts(
        texts=texts,
        embedding=embeddings,
        metadatas=metadatas
    )

    # Step 4: Save index locally
    FAISS_PATH.mkdir(parents=True, exist_ok=True)
    vector_store.save_local(str(FAISS_PATH))

    return vector_store


def load_vector_store():

    if not FAISS_PATH.exists():
        raise FileNotFoundError(
            "FAISS index not found. Please create the vector store first."
        )

    # Load the existing local FAISS index
    vector_store = FAISS.load_local(
        str(FAISS_PATH),
        embeddings,
        allow_dangerous_deserialization=True
    )

    return vector_store


def search_documents(question, k=4, source=None):

    # Load the existing vector store
    vector_store = load_vector_store()

    # Search all documents or filter by a specific source
    search_filter = {"source": source} if source else None

    retrieved_docs = vector_store.similarity_search(
        question,
        k=k,
        filter=search_filter
    )

    return retrieved_docs
