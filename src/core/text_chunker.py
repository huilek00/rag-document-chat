# src/core/text_chunker.py
import re
from typing import List, Dict, Tuple
from .document_processor import read_all_pdfs

def clean_text(text: str) -> str:
    """Clean and normalize text"""
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)

    # Remove page markers we added
    text = re.sub(r'\n--- Page \d+ ---\n', '\n', text)

    # Remove special characters that might cause issues
    text = re.sub(r'[^\w\s.,!?;:()\-$%]', ' ', text)

    return text.strip()

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """Split text into overlapping chunks"""
    words = text.split()
    chunks = []

    for i in range(0, len(words), chunk_size - overlap):
        chunk_words = words[i:i + chunk_size]
        chunk = ' '.join(chunk_words)

        if len(chunk.strip()) > 100:  # Only keep substantial chunks
            chunks.append(chunk.strip())

    return chunks

def process_documents_to_chunks(documents: Dict[str, str]) -> List[Dict]:
    """Process all documents into chunks with metadata"""
    all_chunks = []

    for doc_name, content in documents.items():
        print(f"\nProcessing {doc_name}...")

        # Clean the text
        cleaned_content = clean_text(content)

        # Create chunks
        chunks = chunk_text(cleaned_content)

        print(f"Created {len(chunks)} chunks")

        # Add metadata to each chunk
        for i, chunk in enumerate(chunks):
            chunk_data = {
                'id': f"{doc_name}{i:03d}",
                'document': doc_name,
                'chunk_index': i,
                'text': chunk,
                'length': len(chunk)
            }
            all_chunks.append(chunk_data)

    return all_chunks

def save_chunks_to_file(chunks: List[Dict], filename: str = "processed_chunks.json"):
    """Save processed chunks to file for later use"""
    import json

    with open(f"data/{filename}", 'w', encoding='utf-8') as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)

    print(f"\nSaved {len(chunks)} chunks to data/{filename}")

# Test the chunking
if __name__ == "__main__":
    print("Loading documents...")
    documents = read_all_pdfs()

    if documents:
        print(f"\nProcessing {len(documents)} documents...")
        chunks = process_documents_to_chunks(documents)

        print(f"\n=== PROCESSING SUMMARY ===")
        print(f"Total documents: {len(documents)}")
        print(f"Total chunks: {len(chunks)}")
        print(f"Average chunk length: {sum(c['length'] for c in chunks) // len(chunks)} characters")

        # Show sample chunks
        print(f"\n=== SAMPLE CHUNKS ===")
        for i in range(min(3, len(chunks))):
            chunk = chunks[i]
            print(f"\nChunk ID: {chunk['id']}")
            print(f"Document: {chunk['document']}")
            print(f"Length: {chunk['length']} chars")
            print(f"Text preview: {chunk['text'][:200]}...")

        # Save for later use
        save_chunks_to_file(chunks)

        print(f"\n✅ Text chunking complete! Ready for embedding generation.")
    else:
        print("No documents found. Please add PDF files to the data folder.")