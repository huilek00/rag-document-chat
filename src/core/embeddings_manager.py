# src/core/embeddings_manager.py
import json
import chromadb
from sentence_transformers import SentenceTransformer
from typing import List, Dict
import os

class EmbeddingsManager:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """Initialize embedding model and vector database"""
        print(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        
        print("Setting up ChromaDB...")
        self.chroma_client = chromadb.Client()
        
        # Create or get collection
        try:
            self.collection = self.chroma_client.create_collection(name="documents")
            print("✅ Created new ChromaDB collection")
        except:
            self.collection = self.chroma_client.get_collection(name="documents")
            print("✅ Using existing ChromaDB collection")
    
    def load_chunks_from_database(self) -> List[Dict]:
        """Load processed chunks from database instead of JSON file"""
        try:
            # Import here to avoid circular imports
            from api.database.connection import get_database_session, DatabaseManager

            db = next(get_database_session())
            chunks_data = DatabaseManager.get_all_chunks(db)

            if not chunks_data:
                print("❌ No chunks found in database!")
                return []

            # Convert database chunks to the expected format
            chunks = []
            for chunk in chunks_data:
                chunks.append({
                    'id': chunk.id,
                    'document': chunk.document_id,
                    'chunk_index': chunk.chunk_index,
                    'text': chunk.text_content,
                    'length': chunk.chunk_length
                })

            print(f"✅ Loaded {len(chunks)} chunks from database")
            return chunks

        except Exception as e:
            print(f"❌ Error loading chunks from database: {e}")
            return []

    def load_chunks(self, filename: str = "data/processed_chunks.json") -> List[Dict]:
        """Load processed chunks - try database first, fallback to JSON file"""
        # First try to load from database
        chunks = self.load_chunks_from_database()
        if chunks:
            return chunks

        # Fallback to JSON file if database is empty
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                chunks = json.load(f)
            print(f"✅ Loaded {len(chunks)} chunks from {filename}")
            return chunks
        except FileNotFoundError:
            print(f"❌ File {filename} not found and no chunks in database!")
            return []
    
    def create_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Convert texts to embeddings"""
        print(f"Creating embeddings for {len(texts)} chunks...")
        embeddings = self.model.encode(texts, show_progress_bar=True)
        print("✅ Embeddings created!")
        return embeddings.tolist()
    
    def add_chunks_to_database(self, chunks: List[Dict]):
        """Add chunks with embeddings to vector database"""
        print("Adding chunks to vector database...")
        
        # Extract texts for embedding
        texts = [chunk['text'] for chunk in chunks]
        
        # Create embeddings
        embeddings = self.create_embeddings(texts)
        
        # Prepare data for ChromaDB
        ids = [chunk['id'] for chunk in chunks]
        metadatas = [
            {
                'document': chunk['document'],
                'chunk_index': chunk['chunk_index'],
                'length': chunk['length']
            }
            for chunk in chunks
        ]
        
        # Add to database
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas
        )
        
        print(f"✅ Added {len(chunks)} chunks to vector database!")
    
    def search_similar_chunks(self, query: str, top_k: int = 5) -> Dict:
        """Search for chunks similar to the query"""
        print(f"Searching for: '{query}'")
        
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k
        )
        
        return {
            'query': query,
            'results': [
                {
                    'id': results['ids'][0][i],
                    'document': results['metadatas'][0][i]['document'],
                    'text': results['documents'][0][i][:300] + "...",  # First 300 chars
                    'full_text': results['documents'][0][i],
                    'distance': results['distances'][0][i] if 'distances' in results else None
                }
                for i in range(len(results['ids'][0]))
            ]
        }
    
    def test_search(self):
        """Test the search functionality with sample queries"""
        test_queries = [
            "revenue and income",
            "artificial intelligence and machine learning",
            "competition and challenges",
            "employees and workforce",
            "environmental sustainability"
        ]
        
        print("\n=== TESTING SEARCH FUNCTIONALITY ===")
        
        for query in test_queries:
            print(f"\n🔍 Query: {query}")
            results = self.search_similar_chunks(query, top_k=3)
            
            for i, result in enumerate(results['results'], 1):
                print(f"  {i}. Document: {result['document']}")
                print(f"     Preview: {result['text']}")
                print()

# Main execution
if __name__ == "__main__":
    # Initialize embeddings manager
    em = EmbeddingsManager()
    
    # Load processed chunks
    chunks = em.load_chunks()
    
    if chunks:
        # Add chunks to vector database
        em.add_chunks_to_database(chunks)
        
        # Test search functionality
        em.test_search()
        
        print("\n✅ Vector database setup complete!")
        print("✅ Ready for LLM integration!")
        
        # Interactive search
        print("\n" + "="*50)
        print("Try some queries (type 'quit' to exit):")
        
        while True:
            query = input("\n🔍 Your question: ").strip()
            if query.lower() in ['quit', 'exit', 'q']:
                break
            
            if query:
                results = em.search_similar_chunks(query, top_k=3)
                print("\n📋 Top Results:")
                for i, result in enumerate(results['results'], 1):
                    print(f"\n{i}. {result['document']}")
                    print(f"   {result['text']}")
    
    else:
        print("❌ No chunks found. Please run text_chunker.py first!")