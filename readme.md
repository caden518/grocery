## 🏗️ Architecture

### Workflow Design

The system implements a **State Graph** architecture with the following key components:

```
User Input → Thinking Node (Supervisor) → Routing → Specialized Nodes → Response
                    ↑                                        ↓
                    └────────── Feedback Loop ──────────────┘
```

#### Core Nodes:

1. **Thinking Node (Supervisor)** - Intelligent query classification and routing
2. **Resume Node** - Java developer resume evaluation with expert assessment
3. **Travel Node** - Travel route planning with MCP tool integration
4. **QIMA Info Node** - Company information Q&A using RAG (Retrieval-Augmented Generation)
5. **Joke Node** - Entertainment and joke generation
6. **Other Node** - Fallback for unclassified queries

## 🛠️ Technology Stack

### Core Frameworks

| Technology | Version | Purpose |
|-----------|---------|---------|
| **Python** | 3.12.4 | Programming language |
| **LangGraph** | 1.0.0 | State graph orchestration and workflow management |
| **LangChain OpenAI** | 1.0.0 | LLM integration and chat models |
| **Streamlit** | ≥1.40.0 | Web UI framework |

### AI/ML Components

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **LLM Model** | Azure GPT-4o | Primary language model for all reasoning tasks |
| **Embedding Model** | Azure OpenAI Embeddings | Text vectorization for semantic search |
| **Vector Store** | Redis | Vector database for RAG implementation |
| **Memory** | LangMem + InMemorySaver | Conversation state persistence |

### Integration & Tools

| Tool | Purpose |
|------|---------|
| **MCP (Model Context Protocol)** | External tool integration (e.g., Amap Maps API) |
| **LangChain MCP Adapters** | Bridge between LangChain and MCP servers |
| **FastMCP** | Fast MCP server implementation |
| **Redis Vector Store** | Semantic search and information retrieval |

### Document Processing

| Library | Purpose |
|---------|---------|
| **python-docx** | Word document reading |
| **docx2txt** | Document text extraction |
| **PyPDF2** | PDF document processing |

## 🎭 Agent Capabilities

### 1. Resume Evaluation Agent
- **Purpose**: Automated Java developer resume assessment
- **Features**:
  - Expert-level technical evaluation with 20+ years of experience simulation
  - Structured assessment covering:
    - Technical skills analysis
    - Experience evaluation
    - Strengths and weaknesses identification
    - Hiring recommendations
  - Markdown-formatted output
- **Input Format**: `query#/path/to/resume/file`

### 2. Travel Planning Agent
- **Purpose**: Intelligent travel route planning
- **Features**:
  - Integration with Amap Maps API via MCP
  - Multi-modal transportation recommendations
  - Time and cost estimation
  - Route optimization
- **Technology**: ReAct Agent with external tools

### 3. QIMA Info Agent (RAG-based)
- **Purpose**: Company information Q&A system
- **Features**:
  - Vector-based semantic search
  - Top-K retrieval (K=10) from knowledge base
  - Context-aware answer generation
  - English response output
- **Data Source**: Company information stored in Redis vector database
- **Implementation**: Similarity search with score ranking

### 4. Joke Generation Agent
- **Purpose**: Entertainment and engagement
- **Features**: Context-aware joke generation based on user preferences

### 5. Other Agent
- **Purpose**: Graceful fallback handling for unclassified queries


## 🎯 Key Features

### 1. Intelligent Query Classification
- Automatic intent detection using GPT-4o
- Multi-turn conversation support
- Context-aware routing

### 2. RAG Implementation
- **Vector Store**: Redis with semantic indexing
- **Embedding**: Azure OpenAI Embeddings
- **Retrieval**: Similarity search with configurable K value
- **Generation**: Context-enhanced responses

### 3. MCP Tool Integration
- Async tool loading with error handling
- External API integration (Amap Maps)
- Timeout management (15s)
- Graceful degradation to LLM-only mode on failure

### 4. State Management
- Persistent conversation state using InMemorySaver
- Message history tracking
- Type-based routing state

### 5. Document Processing Pipeline
- Multi-format support (DOCX, PDF, TXT)
- Text extraction and preprocessing
- Content-aware analysis

## 🔧 Configuration

### Environment Variables
The system requires the following configurations:
- `OPEN_AI_KEY` - Azure OpenAI API key
- `OPEN_AI_URL` - Azure OpenAI endpoint
- `OPEN_AI_VERSION` - API version
- `EMBEDDING_UL` - Embedding service URL
- `EMBEDDING_MODEL` - Embedding model name
- `REDIS_HOST` - Redis server host
- `REDIS_PORT` - Redis server port
- `REDIS_USERNAME` - Redis authentication username
- `REDIS_PASSWORD` - Redis authentication password
- `LANGSMITH_KEY` - LangSmith tracing key (optional)

### Model Configuration
- **Chat Model**: GPT-4o with temperature=0.8
- **Embedding Model**: Azure OpenAI Embeddings with chunk_size=16
- **Vector Index**: "qima_info" in Redis


## 🎨 Frontend

- **Framework**: Streamlit
- **Features**: 
  - Real-time streaming responses
  - Interactive chat interface
  - Progress indicators
  - Error message display

## 🏃 Startup
streamlit run src\sts\index.py
http://localhost:8501/
