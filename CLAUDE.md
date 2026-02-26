# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a sales training simulation system where AI virtual customers (played by LLMs) interact with human salespeople for training purposes. The system features three customer archetypes: budget-sensitive, design-focused, and indecisive customers. Salespeople practice their skills through simulated conversations while seeing the AI customer's thought process.

## Development Commands

### Environment Setup
```bash
# Install dependencies with uv (preferred)
uv sync

# Or with pip
pip install -r requirements.txt
```

### Running the Application
```bash
# Start backend FastAPI server (auto-reload enabled)
uv run python app/main.py
# Backend runs at http://localhost:8000

# Start frontend Streamlit UI (in separate terminal)
uv run streamlit run ui/streamlit_app.py
# Frontend runs at http://localhost:8501
```

### Testing
```bash
# Test prompts
uv run python tests/test_prompts.py

# Test agent functionality
uv run python tests/test_agent.py

# Check syntax of modified files
uv run python -m py_compile agents/graph.py agents/memory.py agents/customer_agent.py
```

### API Testing
```bash
# Get available roles
curl http://localhost:8000/roles

# Create session
curl -X POST http://localhost:8000/session/create -H "Content-Type: application/json" -d '{"customer_role": "budget_sensitive"}'

# Send chat message
curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" -d '{"session_id": "SESSION_ID", "customer_role": "budget_sensitive", "message": "你好，想看看黄金手镯"}'
```

## Architecture Overview

### Core Components

**Frontend (Streamlit)**: `ui/streamlit_app.py`
- Web interface for salespeople to interact with AI customers
- Displays conversation history and customer thought process bubbles
- Shows CoT (Chain of Thought) and ToT (Tree of Thoughts) reasoning

**Backend (FastAPI)**: `app/main.py`
- REST API endpoints for session management and chat
- CORS configured for local development
- Error handling with HTTPException

**Agent Layer**: `agents/`
- `customer_agent.py`: Main CustomerAgent class orchestrating conversations
- `graph.py`: LangGraph state machine with CoT and ToT nodes
- `memory.py`: Conversation memory management with compression

**Prompt Engineering**: `prompts/`
- `customer_roles.py`: Three customer archetype definitions
- `sales_stages.py`: Five-stage sales process (greeting → closing)
- `reasoning.py`: CoT and ToT prompt templates

**Data Models**: `models/`
- `schemas.py`: Pydantic models (CustomerRole, SalesStage, ConversationState, etc.)
- `products.py`: Gold bracelet product catalog with 5 products

**Configuration**: `config/settings.py`
- Environment-based configuration (.env file)
- LLM model settings (defaults to glm-4.5-air)
- API keys and service ports

### Key Architectural Patterns

1. **LangGraph State Machine**: Linear flow: `analyze_input → reason → tot_branching → generate_response → update_stage`
2. **Memory Compression**: Limits conversation history, reasoning steps, and ToT branches to prevent token overflow
3. **CoT/ToT Integration**: Chain of Thought for step-by-step reasoning, Tree of Thoughts for multi-path decisions at critical stages
4. **Session-based Conversations**: Each training session maintains state including customer mind, sales stage, and conversation history

### Important Implementation Details

**Customer Memory**: The AI customer has short-term memory (recent conversation history) but may forget earlier discussions. Memory compression in `agents/memory.py` limits storage.

**ToT Triggering**: Tree of Thoughts is only activated at critical decision points: product recommendation, objection handling, and closing stages.

**JSON Parsing**: LLM responses are parsed as JSON with fallback handling for markdown code blocks. Errors result in generic "嗯，好的。" responses.

**API Parameter Fix**: The `/session/create` endpoint requires `Body(..., embed=True)` for CustomerRole enum parameter due to FastAPI's default query parameter behavior.

### Common Development Tasks

**Adding New Customer Roles**:
1. Add enum value to `CustomerRole` in `models/schemas.py`
2. Define role in `ROLE_DEFINITIONS` in `prompts/customer_roles.py`
3. Update any role-specific logic in `agents/graph.py`

**Modifying Sales Process**:
1. Update stage definitions in `prompts/sales_stages.py`
2. Adjust stage detection logic in `agents/graph.py:analyze_input_node`
3. Update frontend stage display in `ui/streamlit_app.py`

**Extending Product Catalog**:
1. Add products to `PRODUCTS` dictionary in `models/products.py`
2. The `format_products_for_prompt()` function automatically includes new products in prompts

**Debugging LLM Responses**:
- Check JSON parsing errors in `agents/graph.py` reasoning nodes
- Look for "JSON解析失败" console output
- Test prompts directly with the LLM if responses are generic

### Configuration Notes

- API keys are loaded from `.env` file (copy from `.env.example`)
- Default LLM is `glm-4.5-air` (compatible with Claude API format)
- Conversation history limited to 20 messages, 10 reasoning steps, 6 ToT branches
- Backend runs on port 8000, frontend on port 8501

### Recent Fixes and Improvements

1. **Fixed 422 error** in `/session/create` endpoint by adding `Body(..., embed=True)`
2. **Implemented ToT reasoning** with multi-branch decision display in frontend
3. **Added memory compression** to prevent token overflow and improve performance
4. **Fixed conversation history** passing to ensure AI remembers previous discussions
5. **Enhanced frontend UI** with DeepSeek-style thought bubbles for CoT/ToT display