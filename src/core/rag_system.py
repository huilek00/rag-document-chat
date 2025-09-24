# src/rag_system.py
from core.embeddings_manager import EmbeddingsManager
from core.llm_manager import LLMManager

class RAGSystem:
    def __init__(self):
        """Initialize the complete RAG system"""
        print("🚀 Initializing RAG System...")

        # Initialize components
        self.embeddings_manager = EmbeddingsManager()
        self.llm_manager = LLMManager()

        # Load chunks
        self.chunks = self.embeddings_manager.load_chunks()
        if not self.chunks:
            print("❌ No chunks found! Run text_chunker.py first")
            return

        # Ensure database has data
        self._check_database()
        print("✅ RAG System Ready!")

    def _check_database(self):
        """Make sure vector database has data"""
        try:
            test = self.embeddings_manager.search_similar_chunks("test", top_k=1)
            if len(test['results']) == 0:
                print("🔄 Adding chunks to database...")
                self.embeddings_manager.add_chunks_to_database(self.chunks)
        except Exception:
            print("🔄 Setting up database...")
            self.embeddings_manager.add_chunks_to_database(self.chunks)

    def _estimate_tokens(self, text: str) -> int:
        """Rough token estimation (1 token ≈ 4 characters)"""
        return len(text) // 4

    def _create_smart_search_queries(self, question: str) -> list:
        """Keep it simple - just use the original question"""
        return [question]

    def ask_question(self, question: str):
        """Ask a question and get an answer with improved retrieval"""
        print(f"\n🔍 Question: {question}")

        # Step 1: Generate smart search queries
        search_queries = self._create_smart_search_queries(question)
        
        # Collect results from multiple queries
        all_results = []
        for query in search_queries:
            print(f"Searching for: '{query}'")
            results = self.embeddings_manager.search_similar_chunks(query, top_k=5)
            all_results.extend(results['results'])

        # Remove duplicates based on text similarity
        unique_results = []
        seen_texts = set()
        for result in all_results:
            # Use first 200 chars as uniqueness key
            text_key = result['text'][:200].strip()
            if text_key not in seen_texts and text_key:
                seen_texts.add(text_key)
                unique_results.append(result)
                if len(unique_results) >= 8:  # Limit to top 8 unique results
                    break

        if not unique_results:
            print("❌ No relevant information found")
            return

        # Step 2: Smart context management with very conservative token limits
        print(f"📑 Processing {len(unique_results)} relevant chunks...")
        
        # Much more conservative token limits
        max_context_tokens = 1500  # Very conservative to avoid 413 errors
        context_chunks = []
        current_tokens = 0
        
        # Add chunks until we approach token limit
        for chunk in unique_results:
            chunk_tokens = self._estimate_tokens(chunk['text'])
            
            if current_tokens + chunk_tokens <= max_context_tokens:
                context_chunks.append(chunk)
                current_tokens += chunk_tokens
            else:
                # Try to fit a truncated version
                remaining_tokens = max_context_tokens - current_tokens
                if remaining_tokens > 100:  # Only if we have meaningful space
                    remaining_chars = remaining_tokens * 3  # Be extra conservative
                    truncated_chunk = chunk.copy()
                    truncated_chunk['text'] = chunk['text'][:remaining_chars] + "..."
                    context_chunks.append(truncated_chunk)
                break
        
        print(f"✅ Using {len(context_chunks)} chunks (~{current_tokens} tokens)")

        # Step 3: Generate answer with fallback for large contexts
        answer = self.llm_manager.generate_answer(question, context_chunks)
        
        # If still failing due to size, try with just the top 2 most relevant chunks
        if "Context still too large" in answer:
            print("🔧 Trying with minimal context...")
            minimal_chunks = context_chunks[:2]
            answer = self.llm_manager.generate_answer(question, minimal_chunks)

        # Step 4: Display results
        print(f"\n🤖 Answer:")
        print("-" * 50)
        print(answer)

        print(f"\n📚 Sources ({len(context_chunks)} chunks used):")
        print("-" * 50)
        for i, result in enumerate(context_chunks, 1):
            print(f"{i}. {result['document']}")
            preview = result['text'][:200].replace('\n', ' ')
            print(f"   {preview}...")
            print()

    def ask_with_custom_search(self, question: str, search_terms: list):
        """Ask a question with user-provided search terms"""
        print(f"\n🔍 Question: {question}")
        print(f"🎯 Custom search terms: {search_terms}")
        
        # Remove duplicates from search terms
        search_terms = list(dict.fromkeys(search_terms))
        
        all_results = []
        for term in search_terms:
            print(f"Searching for: '{term}'")
            results = self.embeddings_manager.search_similar_chunks(term, top_k=4)
            all_results.extend(results['results'])

        # Remove duplicates
        unique_results = []
        seen_texts = set()
        for result in all_results:
            text_key = result['text'][:200].strip()
            if text_key not in seen_texts and text_key:
                seen_texts.add(text_key)
                unique_results.append(result)

        if not unique_results:
            print("❌ No relevant information found")
            return

        # Conservative token management
        context_chunks = []
        current_tokens = 0
        max_tokens = 1200  # Same conservative limit

        for chunk in unique_results:
            chunk_tokens = self._estimate_tokens(chunk['text'])
            if current_tokens + chunk_tokens <= max_tokens:
                context_chunks.append(chunk)
                current_tokens += chunk_tokens
            else:
                break

        print(f"📑 Using {len(context_chunks)} chunks (~{current_tokens} tokens)")
        
        answer = self.llm_manager.generate_answer(question, context_chunks)
        
        print(f"\n🤖 Answer:")
        print("-" * 50)
        print(answer)

    def get_document_summary(self):
        """Get a general summary of all uploaded documents"""
        print("\n📊 DOCUMENT SUMMARY:")
        print("=" * 60)

        # Get a sample of chunks to understand document content
        sample_results = self.embeddings_manager.search_similar_chunks("summary overview", top_k=5)
        
        if sample_results['results']:
            # Group by document
            docs = {}
            for result in sample_results['results']:
                doc_name = result['document']
                if doc_name not in docs:
                    docs[doc_name] = []
                docs[doc_name].append(result['text'][:300])
            
            for doc_name, texts in docs.items():
                print(f"\n📄 {doc_name}:")
                combined_text = "\n".join(texts)
                summary = self.llm_manager.generate_summary(combined_text)
                print(summary)
        else:
            print("No documents found for summary")

    def chat(self):
        """Interactive chat mode"""
        print("\n" + "=" * 60)
        print("💬 RAG CHAT - Ask questions about your documents!")
        print("\nAvailable commands:")
        print("  'quit' or 'exit' - Exit chat")
        print("  'help' - Show this help")
        print("  'summary' - Get document summary")
        print("  'search <terms>' - Search with specific terms")
        print("    Example: search financial results revenue")
        print("=" * 60)

        while True:
            question = input("\n🙋 Your question: ").strip()

            if question.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
            
            elif question.lower() == 'help':
                print("\n📋 Available commands:")
                print("  - Ask any question about your documents")
                print("  - 'search <terms>' - Search with specific terms")
                print("  - 'summary' - Get overview of uploaded documents")
                print("\n💡 Tips:")
                print("  - Be specific in your questions")
                print("  - Use keywords related to what you're looking for")
                print("  - Try different phrasings if you don't get good results")
                continue
            
            elif question.lower() == 'summary':
                self.get_document_summary()
                continue
            
            elif question.lower().startswith('search '):
                search_terms = question[7:].strip().split()
                if search_terms:
                    self.ask_with_custom_search(
                        f"What information is available about: {' '.join(search_terms)}", 
                        search_terms
                    )
                else:
                    print("Please provide search terms after 'search'")
                continue

            if question:
                self.ask_question(question)


# Main execution
if __name__ == "__main__":
    rag = RAGSystem()

    if rag.chunks:
        # Start interactive chat directly
        rag.chat()
    else:
        print("❌ No documents loaded. Please run text_chunker.py first to process your documents.")