import os
import pypdf
from pathlib import Path
from typing import List, Dict

def read_pdf(pdf_path: str) -> str:
    """Extract text from a single PDF file"""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = pypdf.PdfReader(file)
            text = ""

            for page_num, page in enumerate(pdf_reader.pages):
                page_text = page.extract_text()
                text += f"\n--- Page {page_num + 1} ---\n"
                text += page_text

        return text
    except Exception as e:
        print(f"Error reading {pdf_path}: {e}")
        return ""

def read_all_pdfs(data_folder: str = "uploads") -> Dict[str, str]:
    """Read all PDF files in the uploads folder"""
    documents = {}

    # Get all PDF files
    pdf_files = list(Path(data_folder).glob("*.pdf"))

    if not pdf_files:
        print(f"No PDF files found in {data_folder} folder!")
        return documents

    print(f"Found {len(pdf_files)} PDF files:")

    for pdf_file in pdf_files:
        print(f"Reading: {pdf_file.name}")
        text = read_pdf(str(pdf_file))

        if text:
            documents[pdf_file.name] = text
            print(f"✅ Successfully read {pdf_file.name} ({len(text)} characters)")
        else:
            print(f"❌ Failed to read {pdf_file.name}")

    return documents

# Test the function
if __name__ == "__main__":
    docs = read_all_pdfs()

    for filename, content in docs.items():
        print(f"\n=== {filename} ===")
        print(f"Content length: {len(content)} characters")
        print("First 300 characters:")
        print(content[:300])
        print("\n" + "="*50)
