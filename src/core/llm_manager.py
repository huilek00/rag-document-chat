# src/core/llm_manager.py
import os
from typing import List, Dict
from groq import Groq
from dotenv import load_dotenv

class LLMManager:
    def __init__(self):
        """Initialize Groq client"""
        load_dotenv()
        
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found in .env file")
        
        self.client = Groq(api_key=api_key)
        print("✅ Groq client initialized")
    
    def create_prompt(self, query: str, relevant_chunks: List[Dict]) -> str:
        """Create clean prompt without confusing labels"""
        context = ""
        
        # Just combine all the text content without labels
        for chunk in relevant_chunks:
            text = chunk.get('full_text', chunk.get('text', ''))
            context += f"{text}\n\n"
        
        # Simple, clear instructions
        instructions = """
Instructions:
- Answer based only on the provided document excerpts
- Be specific and include relevant details from the context
- If the question asks for a list, provide it in clear bullet points
- Include numbers, dates, and specific facts when available
- If information is not in the provided context, state this clearly
"""

        prompt = f"""Answer the following question based on the provided information.

INFORMATION:
{context}

QUESTION: {query}

{instructions}

ANSWER:"""
        
        return prompt
    
    def generate_answer(self, query: str, relevant_chunks: List[Dict]) -> str:
        """Generate answer using Groq with very conservative token usage"""
        prompt = self.create_prompt(query, relevant_chunks)
        
        # Debug: Check prompt length
        prompt_tokens = len(prompt) // 4
        print(f"Debug: Prompt is ~{prompt_tokens} tokens")
        
        # If prompt is still too large, truncate context further
        if prompt_tokens > 4500:  # More generous limit
            print("🔧 Prompt still too large, truncating context...")
            # Take only first few chunks
            truncated_chunks = relevant_chunks[:4]  # Keep more chunks
            prompt = self.create_prompt(query, truncated_chunks)
            prompt_tokens = len(prompt) // 4
            print(f"🔧 Reduced to ~{prompt_tokens} tokens")
        
        try:
            # More reasonable settings
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=500  # Increased back up
            )
            
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            error_msg = str(e)
            if "413" in error_msg or "Request too large" in error_msg:
                return ("⚠️ Context still too large. Please ask a more specific question. "
                       f"Try: 'search revenue 2024' for targeted results.")
            elif "rate_limit" in error_msg.lower():
                return ("⚠️ Rate limit exceeded. Please wait a moment and try again.")
            else:
                return f"⚠️ Error: {error_msg}"

    def generate_summary(self, text: str, max_length: int = 300) -> str:
        """Generate a summary with length control"""
        # Truncate input text if too long
        if len(text) > 2000:
            text = text[:2000] + "..."
            
        summary_prompt = f"""Provide a concise summary of the following content in about {max_length//4} words. 
Focus on the main points and key information.

Content:
{text}

Summary:"""
        
        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "user", "content": summary_prompt}
                ],
                temperature=0.1,
                max_tokens=200  # Conservative for summaries
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            return f"Summary unavailable: {str(e)}"

# Test the LLM
if __name__ == "__main__":
    try:
        llm = LLMManager()
        
        # Test with generic sample data
        test_chunks = [
            {
                'document': 'sample_document.pdf',
                'text': '''This document contains information about business operations, 
                          including financial results and strategic initiatives. 
                          The company reported strong performance in the last quarter.'''
            }
        ]
        
        answer = llm.generate_answer("What does this document discuss?", test_chunks)
        print(f"\n🧪 Test Answer:\n{answer}")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure to create .env file with GROQ_API_KEY")