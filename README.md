# 🤖 Intelligent Support Agent

An intelligent support agent that processes multimodal requests (text, images, video) and automatically converts them into structured incidents in OpsGenie using LangGraph, Gemini AI, and Model Context Protocol (MCP).

## ✨ Features

- 🧠 **Intelligent Analysis**: Automatically classifies incidents by type, priority (P1-P5), and impact
- 🖼️ **Multimodal**: Processes text, images, and video references
- 🔗 **MCP Integration**: Platform-agnostic connection with OpsGenie (easy to switch to other platforms)
- 🎯 **Automatic Assignment**: Routes incidents to the correct team
- 🌐 **Web Interface**: Interactive UI with Streamlit
- 🇪🇸 **Spanish Responses**: Agent responds in Spanish by default

## 🏗️ Architecture

```
┌─────────────────┐
│ Streamlit UI    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ LangGraph Agent │
│  ┌───────────┐  │
│  │ Analyze   │  │
│  │ Request   │  │
│  └─────┬─────┘  │
│        │        │
│  ┌─────▼─────┐  │
│  │ Create    │  │
│  │ Incident  │  │
│  └─────┬─────┘  │
│        │        │
│  ┌─────▼─────┐  │
│  │ Call      │  │
│  │ Tools     │  │
│  └───────────┘  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ MCP Client      │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌────────┐ ┌────────┐
│ Mock   │ │ Real   │
│ Server │ │OpsGenie│
└────────┘ └────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js (for real OpsGenie MCP server)
- Google Gemini API Key
- (Optional) OpsGenie API Key

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd support-agent

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install langchain langgraph langchain-google-genai pydantic python-dotenv streamlit mcp langchain-mcp-adapters
```

### Configuration

1. Copy the environment variables example file:
```bash
cp .env.example .env
```

2. Edit `.env` and add your Google API key:
```properties
GOOGLE_API_KEY=your_api_key_here
OPSGENIE_API_KEY=your_opsgenie_key  # Optional
```

3. (Optional) To use the real OpsGenie MCP server, uncomment:
```properties
MCP_OPSGENIE_COMMAND=npx
MCP_OPSGENIE_ARGS=-y mcp-opsgenie
```

### Running

```bash
streamlit run src/app.py
```

The application will be available at `http://localhost:8501`

## 📁 Project Structure

```
support-agent/
├── src/
│   ├── agent.py              # Main LangGraph workflow
│   ├── models.py             # Pydantic models (Request, Analysis, Payload)
│   ├── utils.py              # Utilities for multimodal processing
│   ├── app.py                # Streamlit interface
│   ├── mock_opsgenie_server.py  # Mock MCP server for development
│   └── mcp_helper.py         # Helper for MCP client management
├── tests/
│   └── test_agent.py         # Agent tests
├── .env                      # Environment variables (not versioned)
├── .gitignore
├── pyproject.toml
└── README.md
```

## 🎯 Usage

### From the UI

1. Open the application in your browser
2. Describe the problem in the text area
3. (Optional) Attach screenshots
4. Click "Analyze Incident"
5. Review the analysis and automatic incident creation

### From Code

```python
from src.agent import app
from src.models import IncidentRequest
from datetime import datetime

# Create request
req = IncidentRequest(
    text="Production database is down",
    image_paths=[],
    video_paths=[],
    user_id="alice@example.com",
    user_role="admin",
    timestamp=datetime.now().isoformat()
)

# Run agent
result = await app.ainvoke({"request": req, "messages": []})

# View analysis
print(result["analysis"])
```

## 🔧 Advanced Configuration

### Change LLM Model

Edit `src/agent.py`:
```python
llm = ChatGoogleGenerativeAI(
    model="models/gemini-2.5-flash",  # Change here
    temperature=0
)
```

### Use Another Ticketing System

Thanks to MCP, switching from OpsGenie to another platform (PagerDuty, Jira, etc.) only requires:

1. Create/use an MCP server for that platform
2. Update environment variables:
```properties
MCP_PLATFORM_COMMAND=npx
MCP_PLATFORM_ARGS=-y mcp-platform-name
```

### Customize Priorities

Edit the prompt in `src/agent.py` to adjust priority classification logic.

## 🧪 Testing

```bash
# Run tests
python tests/test_agent.py

# With mock server (default)
# Alerts will be printed to console

# With real OpsGenie
# Uncomment MCP lines in .env
```

## 📊 Data Models

### IncidentRequest
```python
{
    "text": "Problem description",
    "image_paths": ["path/to/screenshot.png"],
    "video_paths": [],
    "user_id": "user@example.com",
    "user_role": "admin",
    "timestamp": "2025-12-28T10:00:00"
}
```

### IncidentAnalysis
```python
{
    "summary": "Concise summary",
    "incident_type": "bug",  # bug, outage, performance, security, etc.
    "domain": "backend",
    "priority": "P2",
    "priority_reasoning": "Affects users but workaround exists",
    "impact_analysis": "Technical and business impact",
    "confidence_score": 0.85
}
```

## 🛠️ Development

### Mock Server

The mock server (`src/mock_opsgenie_server.py`) simulates the OpsGenie API for local development:

```bash
# Run manually
python src/mock_opsgenie_server.py
```

### Debugging

Debug logs are printed to `stderr`:
```
DEBUG: Fetched 8 tools: ['opsgenie_create_alert', ...]
DEBUG: Agent Response tool_calls: [...]
```

## 🤝 Contributing

1. Fork the project
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License. See `LICENSE` for details.

## 🙏 Acknowledgments

- [LangChain](https://github.com/langchain-ai/langchain) - LLM orchestration framework
- [LangGraph](https://github.com/langchain-ai/langgraph) - Stateful workflows
- [Model Context Protocol](https://modelcontextprotocol.io/) - Integration protocol
- [Streamlit](https://streamlit.io/) - UI framework
- [Google Gemini](https://ai.google.dev/) - Language model

## 📧 Contact

For questions or support, open an issue on GitHub.

---

**Note**: This is a demonstration project. For production use, consider:
- Implementing authentication and authorization
- Adding data persistence
- Setting up observability (LangSmith, logging)
- Implementing rate limiting
- Adding comprehensive integration tests
