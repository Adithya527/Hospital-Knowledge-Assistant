from pathlib import Path
from document_processor import extract_text_from_pdf, split_documents

project_root = Path(__file__).resolve().parents[2]

pdf_path = project_root / "sample_documents" / "Patient_Admission_Policy.pdf"

pages = extract_text_from_pdf(str(pdf_path))

chunks = split_documents(pages)

print("Total chunks:", len(chunks))

for index, chunk in enumerate(chunks, start=1):
    print(f"\nChunk {index}")
    print("Source:", chunk["source"])
    print("Page:", chunk["page"])
    print("Text:", chunk["text"])
    print("-" * 40)