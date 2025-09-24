# integrate_existing_data.py
"""
Helper script to integrate your existing processed chunks with the new API system
"""
import sys
import json
import os
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

def integrate_existing_data():
    """Integrate existing processed chunks with the new API database"""
    print("🔄 Integrating existing data with new API system...")
    
    # Check if processed chunks exist
    chunks_file = "data/processed_chunks.json"
    if not os.path.exists(chunks_file):
        print("❌ No existing processed chunks found.")
        print("   Run your existing text_chunker.py first, or upload documents via API.")
        return
    
    # Load existing chunks
    with open(chunks_file, 'r', encoding='utf-8') as f:
        chunks = json.load(f)
    
    print(f"📊 Found {len(chunks)} existing chunks")
    
    # Group by document
    doc_groups = {}
    for chunk in chunks:
        doc_name = chunk['document']
        if doc_name not in doc_groups:
            doc_groups[doc_name] = []
        doc_groups[doc_name].append(chunk)
    
    print(f"📄 Found {len(doc_groups)} documents:")
    for doc_name, doc_chunks in doc_groups.items():
        print(f"   - {doc_name}: {len(doc_chunks)} chunks")
    
    # Setup database connection
    try:
        from api.database.connection import get_database_session, DatabaseManager, create_tables
        from api.database.models import Document
        
        # Create tables if they don't exist
        create_tables()
        
        # Get database session
        db = next(get_database_session())
        
        # Add documents to database
        for doc_name, doc_chunks in doc_groups.items():
            # Check if document already exists
            existing_doc = db.query(Document).filter(Document.filename == doc_name).first()
            
            if existing_doc:
                print(f"⚠️  Document {doc_name} already exists in database")
                continue
            
            # Calculate total size (approximate)
            total_text = ''.join([chunk['text'] for chunk in doc_chunks])
            file_size = len(total_text.encode('utf-8'))
            
            # Create document record
            doc_id = DatabaseManager.create_document(
                db, doc_name, doc_name, file_size
            )
            
            # Add chunks to database
            DatabaseManager.create_document_chunks(db, doc_id, doc_chunks)
            
            # Update status
            DatabaseManager.update_document_status(db, doc_id, "completed", len(doc_chunks))
            
            print(f"✅ Added {doc_name} to database ({len(doc_chunks)} chunks)")
        
        db.close()
        print("\n🎉 Data integration complete!")
        print("Your existing documents are now available via the API.")
        
    except Exception as e:
        print(f"❌ Error integrating data: {e}")
        print("Make sure to install the new requirements first:")
        print("pip install -r requirements.txt")

def test_integration():
    """Test that the integration worked"""
    print("\n🧪 Testing integration...")
    
    try:
        from api.database.connection import get_database_session
        from api.database.models import Document
        
        db = next(get_database_session())
        documents = db.query(Document).all()
        
        print(f"📊 Database contains {len(documents)} documents:")
        for doc in documents:
            print(f"   - {doc.original_name} ({doc.status}, {doc.chunk_count} chunks)")
        
        db.close()
        
        if documents:
            print("✅ Integration test passed!")
            return True
        else:
            print("⚠️  No documents found in database")
            return False
            
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 RAG API Data Integration Helper")
    print("=" * 50)
    
    integrate_existing_data()
    test_integration()
    
    print("\n🎯 Next steps:")
    print("1. Start the API: python run_api.py")
    print("2. Visit http://localhost:8000/docs")
    print("3. Test the endpoints!")