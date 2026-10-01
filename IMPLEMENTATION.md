# IMPLEMENTATION.md

# LangChain AI Agent — Implementation

## 1. Architecture

## Architecture

The application uses a connected LangChain architecture. The main runtime is a LangChain Agent that dynamically selects RAG, GitHub, or Gmail tools. LCEL is included for fixed, predictable workflows such as summarization and bug classification.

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

LCEL is a separate fixed-workflow capability in the same LangChain project:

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

# 2. Main Application Flow

```text
                         USER
                           |
                           v
                    +-------------+
                    |   app.py    |
                    | Streamlit UI|
                    +------+------+
                           |
                           v
                  +------------------+
                  | Input Guardrails |
                  +--------+---------+
                           |
                           v
                  +------------------+
                  |    agent.py     |
                  | LangChain Agent |
                  +--------+---------+
                           |
              +------------+------------+
              |            |            |
              v            v            v
          +-------+    +--------+    +-------+
          |  RAG  |    | GitHub |    | Gmail |
          +---+---+    +---+----+    +---+---+
              |            |            |
              +------------+------------+
                           |
                           v
                  +------------------+
                  | Output Guardrail |
                  +--------+---------+
                           |
                           v
                    +-------------+
                    |   app.py    |
                    | Final Answer|
                    +-------------+
```

The agent decides which tool is appropriate at runtime.

---

# 3. LangChain Agent

The main runtime logic is in `agent.py`.

The agent receives the user's request and the available tools.

Conceptually:

```text
User Request
     |
     v
   Agent
     |
     +---- RAG
     |
     +---- GitHub
     |
     +---- Gmail
```

The agent is useful because the tool is not known in advance.

For example:

```text
Who is Ravi Rao?
        |
      Agent
        |
       RAG
```

```text
Show my GitHub repositories.
        |
      Agent
        |
     GitHub
```

```text
Show my latest emails.
        |
      Agent
        |
      Gmail
```

---

# 4. RAG

The employee RAG component is responsible for searching employee information.

The basic flow is:

```text
Employee PDF
     |
     v
Document Loading
     |
     v
Employee Documents
     |
     v
Vector Store
     |
     v
Retriever
     |
     v
Agent
```

Example:

```text
Question:
Who is Ravi Rao?

        |
        v

Employee RAG

        |
        v

Ravi Rao
EMP024
IT
System Administrator
...
```

---

# 5. GitHub Tool

The GitHub component provides access to the user's GitHub operations.

The agent can select GitHub when the user asks about repositories or other supported GitHub operations.

Example:

```text
User
 |
 v
"Show my GitHub repositories."
 |
 v
Agent
 |
 v
GitHub Tool
 |
 v
Repository Results
```

The GitHub repository scope is restricted to the configured user's repositories.

---

# 6. Gmail Tool

The Gmail component provides supported Gmail operations.

Example:

```text
User
 |
 v
"Show my latest emails."
 |
 v
Agent
 |
 v
Gmail Tool
 |
 v
Email Results
```

Gmail authentication is handled separately using Google's OAuth flow.

---

# 7. Input Guardrails

Input guardrails inspect user requests before the agent processes them.

The project includes checks for unsafe or unwanted input such as:

- Prompt injection
- Secret or credential input
- Other configured unsafe requests

The purpose is to prevent unsafe input from reaching the agent unnecessarily.

```text
User Input
    |
    v
Input Guardrails
    |
    +---- blocked ----> Stop
    |
    +---- allowed ----> Agent
```

---

# 8. Tool Argument Guardrails

Tool arguments are checked before sensitive tool operations are executed.

Conceptually:

```text
Agent
  |
  v
Tool Call
  |
  v
Tool Argument Guardrail
  |
  +---- blocked
  |
  +---- allowed
          |
          v
       Tool
```

This is particularly useful for restricting GitHub operations to the intended repository owner/scope.

---

# 9. Tool Result Sanitization

Tool results are inspected before being returned to the model.

For example, suspicious instructions returned by a tool can be detected and removed.

```text
Tool
 |
 v
Tool Result
 |
 v
Sanitization
 |
 +---- suspicious content removed
 |
 v
Safe Result
```

---

# 10. Output Guardrails

The final response is checked before being displayed to the user.

The current QA flow demonstrates sanitization of sensitive information such as:

- Email addresses
- Phone numbers
- Secrets

Example:

```text
Original:
API key: sk-xxxxxxxx

After sanitization:
API key: [REDACTED SECRET]
```

The output flow is:

```text
Agent / Tool Result
       |
       v
Output Guardrail
       |
       v
Final Safe Response
```

---

# 11. LCEL

The file `chains.py` demonstrates LangChain Expression Language.

LCEL is used for workflows where the sequence of operations is known in advance.

The core syntax is:

```python
prompt | llm | StrOutputParser()
```

This means:

```text
Prompt
  |
  v
LLM
  |
  v
Output Parser
  |
  v
String
```

---

# 12. LCEL Summarization Chain

The first chain performs summarization.

```text
Text
 |
 v
ChatPromptTemplate
 |
 v
LLM
 |
 v
StrOutputParser
 |
 v
Summary
```

The function is:

```python
summarize_text(text)
```

It invokes the fixed LCEL pipeline.

---

# 13. LCEL Bug Classification Chain

The second chain classifies a bug.

The supported categories are:

```text
Frontend
Backend
API
Database
Auth
Other
```

The workflow is:

```text
Bug Report
 |
 v
ChatPromptTemplate
 |
 v
LLM
 |
 v
StrOutputParser
 |
 v
Bug Category
```

The function is:

```python
classify_bug(bug)
```

---

# 14. Why Both Agent and LCEL?

They solve different problems.

### Agent

The agent must decide which tool to use.

```text
User
 |
 v
Agent
 |
 +---- RAG
 +---- GitHub
 +---- Gmail
```

### LCEL

The workflow is predetermined.

```text
Input
 |
 v
Prompt
 |
 v
LLM
 |
 v
Parser
 |
 v
Output
```

Therefore, the project does not need to convert the entire application into LCEL.

The agent remains the main application workflow, while `chains.py` demonstrates real LCEL usage.

---

# 15. LLM Configuration

The shared model configuration is in `llm.py`.

The current configuration uses:

```python
ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0,
    api_key=os.getenv("OPENAI_API_KEY"),
)
```

Both the agent and LCEL functionality can use the configured LLM.

---

# 16. Streamlit UI

The UI is implemented in `app.py`.

The UI provides:

- Chat interface
- User messages
- Agent responses
- Tool/source information
- Usage information
- Guardrail status

The UI calls the agent and displays the resulting response.

```text
Browser
   |
   v
Streamlit
   |
   v
run_agent()
   |
   v
LangChain Agent
```

---

# 17. QA

The QA suite tests the application behavior rather than being part of the normal runtime flow.

The QA architecture is:

```text
QA Tests
   |
   +---- RAG Test
   |
   +---- GitHub Test
   |
   +---- Gmail Test
   |
   +---- Prompt Injection Test
   |
   +---- Secret Detection Test
   |
   +---- GitHub Scope Test
   |
   +---- Tool Result Test
   |
   +---- Output Sanitization Test
```

This keeps testing separate from the production runtime.

---

# 18. Complete Project Architecture

```text
                              USER
                                |
                                v
                         +-------------+
                         |   app.py    |
                         | Streamlit UI|
                         +------+------+
                                |
                                v
                       +------------------+
                       | Input Guardrails |
                       +--------+---------+
                                |
                                v
                       +------------------+
                       |    agent.py     |
                       | LangChain Agent |
                       +--------+---------+
                                |
                   +------------+------------+
                   |            |            |
                   v            v            v
               +-------+    +--------+    +-------+
               |  RAG  |    | GitHub |    | Gmail |
               +-------+    +--------+    +-------+
                   |            |            |
                   +------------+------------+
                                |
                                v
                       +------------------+
                       | Output Guardrail |
                       +--------+---------+
                                |
                                v
                              USER


                 SEPARATE FIXED LCEL WORKFLOWS

                         chains.py
                            |
                 +----------+----------+
                 |                     |
                 v                     v
          Summarization          Classification
                 |                     |
                 v                     v
             Prompt                Prompt
                 |                     |
                 v                     v
               LLM                   LLM
                 |                     |
                 v                     v
              Parser                Parser
                 |                     |
                 v                     v
              Summary              Category
```

---

# 19. Design Principle

The project deliberately does not use LCEL for everything.

Use:

```text
Agent → when the model must decide what to do.
```

Use:

```text
LCEL → when the steps are already known.
```

This keeps the application architecture simple and avoids adding unnecessary LLM calls or routing layers.
