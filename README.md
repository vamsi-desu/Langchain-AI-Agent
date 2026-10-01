# LangChain MCP AI Agent

A LangChain-based AI assistant that combines **LLM integration, RAG, MCP tools, GitHub, Gmail, guardrails, QA testing, Streamlit UI, and LCEL chains** into a single application.

The project demonstrates how LangChain can be used to build an AI application that can interact with external tools while applying validation and safety checks around the workflow.

---

## 1. Introduction

This project is a **LangChain AI Agent application** with a Streamlit chat interface.

The application accepts a user's request through the UI and processes it through a controlled workflow involving:

- Streamlit UI
- Input guardrails
- LangChain Agent
- OpenAI LLM
- Tool guardrails
- Employee RAG
- GitHub tools
- Gmail tools
- Tool-result sanitization
- Output guardrails
- Final response

The project also contains **LCEL (LangChain Expression Language) chains** for workflows where the sequence of operations is already known and predictable.

The important design principle is:

> **Use an Agent when the model needs to decide which tool or action is required. Use LCEL when the workflow is fixed and predictable.**

---

# 2. Project Objectives

1. Build an AI application using LangChain.
2. Integrate an OpenAI LLM.
3. Implement Employee RAG for document-based information retrieval.
4. Integrate GitHub functionality.
5. Integrate Gmail functionality.
6. Implement guardrails around user input, tool arguments, tool results, and final output.
7. Implement QA testing for the application.
8. Build a ChatGPT-style interface using Streamlit.
9. Demonstrate LCEL chains for fixed workflows.
10. Demonstrate MCP-based tool integration.

---

# 3. Features

- **LangChain Agent** — dynamically determines which tool is required.
- **Employee RAG** — retrieves employee information from the employee dataset/PDF.
- **GitHub Integration** — repositories, files, issues, code search, and user information.
- **Gmail Integration** — configured email search, read, and send operations.
- **Guardrails** — input validation, prompt-injection checks, secret detection, tool-argument validation, result sanitization, and output sanitization.
- **QA Testing** — automated tests for application behavior.
- **Streamlit UI** — chat-based interface.
- **LCEL Chains** — fixed workflows such as summarization and bug classification.
- **OpenAI LLM** — model layer for the application.

---

# 4. Architecture

The main runtime is Agent-based because the model dynamically determines whether a request requires RAG, GitHub, Gmail, or another available tool.

```mermaid
flowchart TD

    USER["User"]
    UI["app.py<br/>Streamlit UI"]
    INPUT["Input Guardrails<br/>prompt injection<br/>secret detection<br/>unsafe input"]
    AGENT["agent.py<br/>LangChain Agent"]
    LLM["llm.py<br/>ChatOpenAI"]
    TOOLGUARD["Tool Guardrails<br/>argument validation"]
    RAG["RAG<br/>Employee Retriever"]
    GITHUB["GitHub Tools<br/>repositories / files / issues"]
    GMAIL["Gmail Tools<br/>search / read / send"]
    RESULT["Tool Result Sanitization"]
    OUTPUT["Output Guardrails<br/>PII / secret redaction"]
    RESPONSE["Final Response"]
    LCEL["chains.py<br/>LCEL"]
    SUMMARY["Summarization Chain"]
    CLASSIFY["Bug Classification Chain"]
    PARSER1["StrOutputParser"]
    PARSER2["StrOutputParser"]

    USER --> UI
    UI --> INPUT
    INPUT --> AGENT
    AGENT --> LLM
    LLM --> AGENT
    AGENT --> TOOLGUARD
    TOOLGUARD --> RAG
    TOOLGUARD --> GITHUB
    TOOLGUARD --> GMAIL
    RAG --> RESULT
    GITHUB --> RESULT
    GMAIL --> RESULT
    RESULT --> AGENT
    AGENT --> OUTPUT
    OUTPUT --> RESPONSE
    RESPONSE --> UI
    UI --> USER

    AGENT -. "fixed workflows can use" .-> LCEL
    LCEL --> SUMMARY
    LCEL --> CLASSIFY
    SUMMARY --> PARSER1
    CLASSIFY --> PARSER2
    PARSER1 --> RESPONSE
    PARSER2 --> RESPONSE
```

### Main Runtime Flow

```text
User
  ↓
Streamlit UI
  ↓
Input Guardrails
  ↓
LangChain Agent
  ↓
LLM decides which tool is required
  ↓
Tool Guardrails
  ↓
RAG / GitHub / Gmail
  ↓
Tool Result Sanitization
  ↓
Agent
  ↓
Output Guardrails
  ↓
Final Response
```

### LCEL Flow

```text
chains.py
   │
   ├── Summarization
   │      ↓
   │   Prompt → LLM → StrOutputParser
   │
   └── Classification
          ↓
       Prompt → LLM → StrOutputParser
```

---

# 5. Agent vs LCEL

## Agent

Use the Agent when the model needs to decide what to do.

```text
"Who is Ravi Rao?"
        ↓
      Agent
        ↓
       RAG
```

```text
"Show my GitHub repositories."
        ↓
      Agent
        ↓
     GitHub
```

```text
"Show my latest emails."
        ↓
      Agent
        ↓
      Gmail
```

## LCEL

Use LCEL when the workflow is already known.

```text
Text
 ↓
Prompt
 ↓
LLM
 ↓
Parser
 ↓
Summary
```

The basic LCEL syntax is:

```python
prompt | llm | StrOutputParser()
```

The distinction is:

```text
Agent → Model decides what to do

LCEL  → Developer defines what to do
```

---

# 6. Project Structure

```text
langchain_mcp_agent/
│
├── app.py
├── agent.py
├── llm.py
├── chains.py
├── requirements.txt
├── pyproject.toml
├── .env
│
├── rag/
│   ├── __init__.py
│   └── retriever.py
│
├── tools/
│   ├── github/
│   │   ├── __init__.py
│   │   └── ...
│   │
│   └── gmail/
│       ├── __init__.py
│       └── ...
│
├── guardrails/
│   ├── __init__.py
│   └── ...
│
├── qa/
│   ├── __init__.py
│   └── ...
│
├── Employee_Details_100.pdf
├── README.md
└── IMPLEMENTATION.md
```

---

# 7. File-by-File Explanation

## `app.py`

The Streamlit user interface.

Responsibilities:

- Start the Streamlit application.
- Display the chat interface.
- Accept user questions.
- Send requests to the application workflow.
- Display final responses.
- Maintain the conversational UI.

```text
User
 ↓
app.py
 ↓
Application workflow
 ↓
Response
 ↓
app.py
 ↓
User
```

## `agent.py`

Contains the LangChain Agent configuration.

Responsibilities:

- Create/configure the Agent.
- Connect the LLM.
- Register available tools.
- Allow the model to decide which tool is required.
- Execute the selected tool workflow.

```text
User Question
      ↓
    Agent
      ↓
 ┌────┼─────┐
 ↓    ↓     ↓
RAG GitHub Gmail
```

## `llm.py`

Contains the LLM configuration and model initialization.

```text
Application
    ↓
llm.py
    ↓
OpenAI Chat Model
```

Keeping this separate makes model configuration easier to maintain.

## `chains.py`

Contains the LCEL chains.

It demonstrates fixed workflows using LangChain Expression Language:

```python
prompt | llm | StrOutputParser()
```

Typical examples include:

- Summarization
- Bug classification

This file does not replace the Agent. It demonstrates where LCEL is appropriate.

## `rag/retriever.py`

Contains Employee RAG/retrieval functionality.

```text
User Question
      ↓
RAG Retriever
      ↓
Relevant Employee Information
      ↓
Agent
      ↓
Final Answer
```

## `tools/github/`

Contains GitHub-related tools, such as:

- Get GitHub user information
- List repositories
- Get repository details
- List repository files
- Get file contents
- Search code
- Search issues
- Create issues

## `tools/gmail/`

Contains Gmail-related functionality.

Depending on the configured tools, it can support:

- Searching emails
- Reading emails
- Sending emails

Gmail authentication uses the configured OAuth credentials.

## `guardrails/`

Contains runtime safety and validation logic.

### Input Guardrails

```text
User Input
 ↓
Input Guardrails
 ↓
Agent
```

Possible checks include:

- Prompt injection
- Unsafe input
- Secret/API-key detection

### Tool Guardrails

```text
Agent
 ↓
Tool Guardrails
 ↓
Tool
```

These validate tool arguments before execution.

### Output Guardrails

```text
Agent
 ↓
Output Guardrails
 ↓
User
```

These can detect or sanitize sensitive information such as PII or secrets.

## `qa/`

Contains automated tests for:

- RAG
- GitHub
- Gmail
- Guardrails
- Sanitization
- Application behavior

Run with:

```powershell
uv run python -m pytest
```

## `Employee_Details_100.pdf`

Contains employee information used by the RAG component.

Example:

```text
"Who is Ravi Rao?"
        ↓
Employee RAG
        ↓
Relevant employee data
        ↓
Answer
```

## `requirements.txt`

Contains Python dependencies required by the project.

Install with:

```powershell
uv pip install -r requirements.txt
```

## `pyproject.toml`

Contains Python project configuration and is used by `uv` for project/dependency management.

## `.env`

Stores environment-specific configuration and secrets.

Example:

```env
OPENAI_API_KEY=your_openai_api_key
GITHUB_TOKEN=your_github_token
```

Do not commit real credentials to GitHub.

## `README.md`

Documents:

- Project purpose
- Architecture
- Features
- Project structure
- Setup
- Usage
- Testing
- Design decisions

## `IMPLEMENTATION.md`

Provides the deeper technical explanation of the architecture and implementation.

`README.md` explains **what the project is and how to run it**.

`IMPLEMENTATION.md` explains **how the internal architecture works**.

---

# 8. Prerequisites

Install:

- Python
- `uv`
- Git
- OpenAI API access
- GitHub token if GitHub functionality is required
- Gmail OAuth credentials if Gmail functionality is required

Verify:

```powershell
python --version
uv --version
```

---

# 9. Installation

Clone the repository:

```powershell
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

Enter the project:

```powershell
cd <PROJECT_DIRECTORY>
```

Install dependencies:

```powershell
uv pip install -r requirements.txt
```

---

# 10. Environment Configuration

Create `.env` in the project root:

```env
OPENAI_API_KEY=your_openai_api_key
GITHUB_TOKEN=your_github_token
```

Configure the Gmail OAuth credentials required by the Gmail tools.

Never expose credentials in:

- GitHub repositories
- README files
- Source code
- Screenshots
- Logs

Recommended `.gitignore` entries:

```text
.env
*.json
__pycache__/
.pytest_cache/
```

---

# 11. Run the Application

Start Streamlit:

```powershell
uv run streamlit run app.py
```

Open the local URL shown by Streamlit in your browser.

---

# 12. How to Use the Project

## Employee RAG

Ask:

```text
Who is Ravi Rao?
```

The Agent can route the request to Employee RAG.

## GitHub

Ask:

```text
Show my GitHub repositories.
```

Other examples:

```text
Show the files in my repository.

Get the contents of this file.

Search for issues related to authentication.

Search the repository for a specific piece of code.
```

## Gmail

Ask:

```text
Show my latest emails.
```

Other email operations depend on the configured Gmail tools.

---

# 13. Testing LCEL Chains

Run:

```powershell
uv run python chains.py
```

The fixed workflows can be tested independently.

Example:

```text
Input
 ↓
Summarization Prompt
 ↓
LLM
 ↓
StrOutputParser
 ↓
Summary
```

and:

```text
Bug Report
 ↓
Classification Prompt
 ↓
LLM
 ↓
StrOutputParser
 ↓
Classification
```

---

# 14. QA Testing

Run:

```powershell
uv run python -m pytest
```

The QA suite verifies application behavior independently from normal user interaction.

Typical coverage:

```text
RAG
GitHub
Gmail
Guardrails
Sanitization
Application behavior
```

---

# 15. Guardrails vs QA

These components solve different problems.

### Guardrails

Guardrails control runtime behavior.

```text
User
 ↓
Guardrail
 ↓
Agent
 ↓
Tool
 ↓
Guardrail
 ↓
Response
```

### QA

QA verifies application behavior.

```text
Test Case
   ↓
Application
   ↓
Expected Result
   ↓
Pass / Fail
```

In simple terms:

```text
Guardrails → control runtime behavior

QA         → verify runtime behavior
```

---

# 16. Why LangChain?

LangChain provides components for:

- LLM integration
- Prompt management
- Agents
- Tools
- Tool calling
- RAG
- LCEL
- Output parsing
- Application orchestration

The project uses these capabilities to build the application without manually implementing every integration.

---

# 17. Why LCEL?

LCEL is useful when the workflow is predictable.

```text
Prompt
 ↓
LLM
 ↓
Parser
```

The developer controls the sequence.

LCEL is therefore suitable for:

- Summarization
- Classification
- Rewriting
- Extraction
- Transformation

---

# 18. Why an Agent?

The application has multiple tools, and the user does not need to explicitly specify which tool should be used.

```text
"Who is Ravi Rao?"
        ↓
       RAG
```

```text
"Show my GitHub repositories."
        ↓
      GitHub
```

```text
"Show my latest emails."
        ↓
      Gmail
```

The Agent allows the LLM to determine the appropriate tool based on the request.

---

# 19. Why Not Convert Everything to LCEL?

The complete application should not be forced into one LCEL pipeline.

The main application has dynamic tool selection:

```text
Question A → RAG

Question B → GitHub

Question C → Gmail
```

That is an Agent-style problem.

LCEL is therefore used only where the workflow is fixed.

```text
Dynamic workflow
      ↓
    Agent

Fixed workflow
      ↓
     LCEL
```

---

# 20. Future Extension

LangGraph can be introduced later if the workflow requires:

- Loops
- Conditional branching
- Retries
- Stateful execution
- Human-in-the-loop workflows
- Complex multi-step orchestration

For example:

```text
Agent
 ↓
Tool
 ↓
Check Result
 ↓
Retry
 ↓
Tool
 ↓
Validate
 ↓
Continue
```

For the current fixed workflows, adding LangGraph is not necessary.

---

# 21. Complete Workflow Summary

```text
                         USER
                           │
                           ▼
                    ┌─────────────┐
                    │   app.py    │
                    │ Streamlit UI│
                    └──────┬──────┘
                           │
                           ▼
                  ┌──────────────────┐
                  │ Input Guardrails │
                  └────────┬─────────┘
                           │
                           ▼
                  ┌──────────────────┐
                  │ LangChain Agent  │
                  └────────┬─────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │     LLM     │
                    └──────┬──────┘
                           │
                    Tool Selection
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
            RAG         GitHub        Gmail
              │            │            │
              └────────────┼────────────┘
                           ▼
                 Tool Result Sanitization
                           │
                           ▼
                         Agent
                           │
                           ▼
                  Output Guardrails
                           │
                           ▼
                    Final Response
                           │
                           ▼
                    Streamlit UI
```

Alongside the main runtime:

```text
                 Fixed Workflow
                      │
                      ▼
                  chains.py
                      │
             ┌────────┴────────┐
             ▼                 ▼
        Summarization      Classification
             │                 │
             ▼                 ▼
           Prompt            Prompt
             │                 │
             ▼                 ▼
            LLM               LLM
             │                 │
             ▼                 ▼
       StrOutputParser   StrOutputParser
             │                 │
             └────────┬────────┘
                      ▼
                 Final Output
```

---

# 22. Key Technologies

| Technology | Purpose |
|---|---|
| Python | Application development |
| LangChain | LLM application framework |
| LCEL | Fixed/predictable workflows |
| OpenAI | LLM integration |
| MCP | Tool/server integration |
| RAG | Employee information retrieval |
| GitHub | Repository and code operations |
| Gmail | Email operations |
| Streamlit | Chat-based UI |
| Pytest | QA testing |
| Guardrails | Runtime validation and sanitization |
| uv | Python environment and dependency management |

---

# 23. Key Takeaway

The project uses the simplest LangChain abstraction that matches each workflow.

```text
Streamlit
   ↓
User Interface

Guardrails
   ↓
Safety and validation

Agent
   ↓
Dynamic tool selection

RAG / GitHub / Gmail
   ↓
External capabilities

LCEL
   ↓
Fixed workflows

QA
   ↓
Behavior verification
```

**Agent:** use when tool selection is dynamic.

**LCEL:** use when the sequence is fixed.

**LangGraph:** introduce only when stateful, branching, looping, retry, or complex orchestration is actually required.
