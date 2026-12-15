
from pathlib import Path

from document_processor import (
    extract_text_from_pdf,
    split_documents
)

from vector_store import create_vector_store


# Get the project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Folder containing all hospital PDF documents
DOCUMENTS_DIR = BASE_DIR / "sample_documents"


def main():

    print("Step 1: Finding PDF documents...")

    pdf_files = sorted(DOCUMENTS_DIR.glob("*.pdf"))

    if not pdf_files:
        print("No PDF documents found!")
        return

    print(f"Found {len(pdf_files)} PDF documents.")

    all_chunks = []

    # Process every PDF document
    for pdf_path in pdf_files:

        print(f"\nProcessing: {pdf_path.name}")

        print("Extracting text...")
        pages = extract_text_from_pdf(str(pdf_path))

        print("Splitting into chunks...")
        chunks = split_documents(pages)

        print(f"Chunks created: {len(chunks)}")

        all_chunks.extend(chunks)

    if not all_chunks:
        print("No text extracted from the PDF documents.")
        return

    print("\nStep 2: Creating FAISS vector index...")

    vector_store = create_vector_store(all_chunks)

    print("\nStep 3: Testing similarity search...")

    question = "What identification document is required for patient admission?"

    results = vector_store.similarity_search(question, k=3)

    for result in results:

        print("\nRetrieved Text:")
        print(result.page_content)

        print("Source:", result.metadata["source"])
        print("Page:", result.metadata["page"])

    print("\n================================")
    print("FAISS indexing completed!")
    print("Total PDF documents:", len(pdf_files))
    print("Total chunks indexed:", len(all_chunks))
    print("================================")


if __name__ == "__main__":
    main()
