# RAG-Powered Document Chat System

An intelligent document chat system that enables users to upload documents (PDF, TXT, DOCX) and interact with them through natural language queries using **Retrieval-Augmented Generation (RAG)** technology.

![Home Page UI](screenshots/Screenshot_home.png)

[Demo Video](https://drive.google.com/file/d/17xjD-1wAe9tMmJ4j3_9qA-R2gToAWI9W/view?usp=sharing)

## 🎯 Project Overview

This system demonstrates end-to-end AI application development from document processing to deployment. Users can upload documents, and the system processes them into searchable chunks using vector embeddings, allowing natural language queries with contextual responses and source citations.

## ✨ Key Features

* **Document Processing Pipeline**: Multi-format support (PDF, TXT, DOCX) with intelligent chunking
* **Vector Database Integration**: ChromaDB for semantic search with similarity scoring
* **RAG Implementation**: Context-aware responses with source attribution
* **RESTful API**: Comprehensive FastAPI backend with Swagger documentation
* **Modern Frontend**: Streamlit interface with file upload management and chat system
* **Database Integration**: SQLAlchemy with SQLite/PostgreSQL support
* **Deployment**: Docker containerization with monitoring and health checks

## 🔧 Technology Stack

- **Python 3.11**  
- **FastAPI**: Web framework for building REST APIs with automatic **Swagger UI** and **OpenAPI** docs  
- **SQLAlchemy**: ORM for database operations  
- **SQLite/PostgreSQL**: Database for storing document metadata  
- **ChromaDB**: Vector database for semantic search  
- **Sentence Transformers**: For generating document embeddings  
- **Groq API**: LLM integration for response generation  
- **Streamlit**: For building the interactive web interface with file upload and chat functionality  
- **Docker**: Containerization for consistent deployment across environments  

## 🚀 Setup Guidelines

### Prerequisites
* Python 3.11 or higher
* Git for version control
* Groq API key (free tier available)
* Docker (optional, if you prefer containerized deployment)  

### Installation & Setup

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/rag-document-chat.git
cd rag-document-chat
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Create environment file**
```bash
touch .env
```

#### Getting Your Groq API Key
1. Visit [Groq Console](https://console.groq.com/)
2. Sign up for free account
3. Navigate to API Keys section
4. Create new API key
5. Copy and paste into your `.env` file

Add the following to your `.env` file:
```env
# Replace 'your_groq_api_key_here' with your actual Groq API key
GROQ_API_KEY=your_groq_api_key_here
DEBUG=true
DATABASE_URL=sqlite:///./rag_chat.db
HOST=0.0.0.0
PORT=8000
```
5. **Run the application**
```bash
python run_full_stack.py
```

**Access the application**: http://localhost:8501

### (Optional) Run with Docker

1. **Install Docker**  
   - [Download Docker Desktop](https://www.docker.com/products/docker-desktop) (Windows/macOS)  
   - Or follow the [Docker Engine installation guide](https://docs.docker.com/engine/install/) (Linux)  

2. **Build and start the container**  
   ```bash
   chmod +x build-fast.sh
   ./build-fast.sh


### Testing the System

#### Using the Web Interface
1. Open http://localhost:8501

![Home Page](screenshots/Screenshot_home.png)

2. Upload a document (PDF / TXT / DOCX) via the interface

![Document Page](screenshots/Screenshot_document.png)

3. Wait for processing to complete

4. Navigate to Chat page and ask questions about your document

![Document Page](screenshots/Screenshot_chat.png)

#### Using the API (Swagger UI)
1. Open http://localhost:8000/docs

![Swagger UI](screenshots/Screenshot_SwaggerUI.png)

2. Try the `/api/v1/documents/upload` endpoint
3. Upload a document using the interface
4. Use `/api/v1/chat/query` to ask questions
5. Check document status with `/api/v1/documents`

## 🔧 Troubleshooting

**Common Issues:**
- **Import errors**: Ensure you're in the correct directory and virtual environment is activated
- **API key errors**: Verify GROQ_API_KEY is set correctly in `.env`
- **Port conflicts**: Check if ports 8000 or 8501 are already in use

**Getting Help:**
- Verify API health: `curl http://localhost:8000/api/v1/health`
- Test individual components before running full system

## 📌 Conclusion & Future Improvements  

This project demonstrates the end-to-end development of a RAG-powered document chat system, from document ingestion and vector storage to natural language querying and deployment. While the current version focuses on text-based documents, there is strong potential to expand the system into a multimodal application.  

Future versions could integrate vision-language models to enable multimodal capabilities, allowing users to not only chat with text documents but also analyze images, scanned documents, and diagrams.  
