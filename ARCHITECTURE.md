# Cortex-R Agent Architecture

## Overview

Cortex-R is a reasoning-driven AI agent framework that uses external tools and memory to solve complex tasks step-by-step. The architecture follows a modular design with clear separation of concerns.

## Architecture Components

### 1. Core Components

#### **Agent Loop (`core/loop.py`)**
- **Purpose**: Main execution engine that orchestrates the agent's reasoning cycle
- **Key Features**:
  - Multi-step execution with configurable max steps (default: 3)
  - Lifeline system for retry mechanisms (default: 3 retries per step)
  - Handles FINAL_ANSWER and FURTHER_PROCESSING_REQUIRED responses
  - Sandboxed Python execution for generated plans

#### **Agent Context (`core/context.py`)**
- **Purpose**: Maintains session state, user input, memory, and agent configuration
- **Key Features**:
  - Session management with unique IDs
  - Memory integration
  - Task progress tracking
  - Agent profile configuration

#### **Multi-MCP Session (`core/session.py`)**
- **Purpose**: Manages multiple Model Context Protocol (MCP) servers
- **Key Features**:
  - Stateless design with fresh connections per tool call
  - Tool discovery and mapping across multiple servers
  - Server-specific tool routing

#### **Strategy (`core/strategy.py`)**
- **Purpose**: Determines decision-making strategies and prompt selection
- **Modes**:
  - Conservative: Single-step, focused execution
  - Exploratory: Multi-step with parallel/sequential exploration

### 2. Processing Modules

#### **Perception (`modules/perception.py`)**
- **Purpose**: Analyzes user input and selects relevant MCP servers
- **Process**:
  1. Extracts intent, entities, and tool hints from user query
  2. Maps query to appropriate MCP servers based on capabilities
  3. Returns structured PerceptionResult with selected servers

#### **Decision (`modules/decision.py`)**
- **Purpose**: Generates executable Python plans using available tools
- **Process**:
  1. Takes user input, perception results, and tool descriptions
  2. Uses LLM to generate async `solve()` function
  3. Validates function structure before execution

#### **Action (`modules/action.py`)**
- **Purpose**: Executes generated plans in sandboxed environment
- **Features**:
  - Safe Python execution with MCP tool access
  - Result parsing and validation
  - Error handling and reporting

#### **Memory (`modules/memory.py`)**
- **Purpose**: Persistent storage and retrieval of conversation history
- **Features**:
  - Session-based memory organization
  - Tool interaction logging
  - Searchable conversation history

### 3. Model Management

#### **Model Manager (`modules/model_manager.py`)**
- **Purpose**: Abstracts LLM interactions across different providers
- **Supported Models**:
  - Google Gemini (gemini-2.0-flash)
  - Ollama models (phi4, gemma3:12b, qwen2.5:32b)
- **Features**:
  - Configurable model selection
  - Unified text generation interface
  - Error handling and fallbacks

### 4. MCP Servers

#### **Math Server (`mcp_server_1.py`)**
- **Tools**: Basic math operations, string conversions, Fibonacci, Python sandbox
- **Capabilities**: Mathematical computations and data transformations

#### **Documents Server (`mcp_server_2.py`)**
- **Tools**: PDF extraction, webpage conversion, document search
- **Capabilities**: Document processing and web content extraction

#### **Web Search Server (`mcp_server_3.py`)**
- **Tools**: DuckDuckGo search, HTML download
- **Capabilities**: Internet search and web content retrieval

## Data Flow

```
User Input → Perception → Decision → Action → Result
     ↓           ↓          ↓         ↓        ↓
   Context → Server    → Plan    → Execute → Memory
            Selection   Generation  Tools    Storage
```

### Detailed Flow:

1. **Input Processing**: User query enters through `agent.py`
2. **Context Creation**: `AgentContext` initialized with session management
3. **Perception Phase**: Query analyzed, relevant MCP servers selected
4. **Planning Phase**: LLM generates executable `solve()` function using available tools
5. **Execution Phase**: Plan executed in sandboxed environment with MCP tool access
6. **Result Processing**: Output parsed for FINAL_ANSWER or FURTHER_PROCESSING_REQUIRED
7. **Memory Storage**: Interaction logged for future reference

## Configuration

### Agent Profile (`config/profiles.yaml`)
- **Strategy Settings**: Planning mode, exploration mode, max steps, lifelines
- **Memory Configuration**: Storage location, summarization settings
- **LLM Configuration**: Model selection, embedding settings
- **MCP Server Definitions**: Server scripts, capabilities, descriptions

### Model Configuration (`config/models.json`)
- **Model Definitions**: Gemini and Ollama model configurations
- **API Settings**: Endpoints, authentication, model parameters

## Key Design Patterns

### 1. **Modular Architecture**
- Clear separation between perception, decision, and action
- Pluggable MCP servers for extensibility
- Configurable strategies and models

### 2. **Stateless MCP Integration**
- Fresh connections per tool call for reliability
- Tool discovery and mapping at initialization
- Server-specific error handling

### 3. **Memory-Driven Learning**
- Persistent conversation history
- Tool interaction logging
- Session-based context management

### 4. **Sandboxed Execution**
- Safe Python code execution
- MCP tool access within sandbox
- Error containment and reporting

### 5. **Retry Mechanisms**
- Lifeline system for step-level retries
- Graceful error handling
- Fallback strategies

## Error Handling

- **Import Errors**: Fixed Google Generative AI import issues
- **Path Issues**: Corrected Windows to Mac path mappings
- **Dependency Management**: Proper Python version requirements (3.10+)
- **MCP Server Errors**: Graceful degradation when servers fail
- **Execution Errors**: Sandboxed error containment

## Scalability Considerations

- **Horizontal Scaling**: Multiple MCP servers can be added
- **Model Flexibility**: Support for various LLM providers
- **Memory Optimization**: Configurable memory retention policies
- **Tool Extensibility**: Easy addition of new MCP tools

This architecture provides a robust, extensible framework for building reasoning-driven AI agents with external tool integration and persistent memory capabilities.
