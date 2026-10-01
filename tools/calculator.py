from langchain.agents import create_agent

from llm import llm
from tools.calculator import calculator


# ============================================================
# SYSTEM PROMPT
# ============================================================

SYSTEM_PROMPT = """
You are an AI assistant specializing in:

- AI Agents
- LangChain
- LangGraph
- Model Context Protocol (MCP)
- RAG
- LLMs
- AI Testing

Important:
In this project, MCP means Model Context Protocol unless
the user explicitly specifies another meaning.

Answer questions clearly and accurately.

You have access to a calculator tool.

Use the calculator tool whenever the user asks you to
perform a mathematical calculation.

For normal knowledge questions, answer using the LLM directly.
"""


# ============================================================
# CREATE LANGCHAIN AGENT
# ============================================================

agent = create_agent(
    model=llm,
    tools=[calculator],
    system_prompt=SYSTEM_PROMPT,
)


# ============================================================
# AGENT FUNCTION
# ============================================================

def ask_agent(question: str) -> str:
    """
    Send a question to the LangChain agent
    and return the final assistant response.
    """

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": question,
                }
            ]
        }
    )

    # The last message contains the final response.
    return result["messages"][-1].content


# ============================================================
# COMMAND-LINE CHAT
# ============================================================

if __name__ == "__main__":

    print("=" * 50)
    print("          LangChain AI Agent")
    print("=" * 50)
    print("Available tool: Calculator")
    print("Type 'exit' or 'quit' to stop.")
    print()

    while True:

        question = input("You: ").strip()

        # Exit command
        if question.lower() in {"exit", "quit"}:
            print("\nGoodbye!")
            break

        # Ignore empty input
        if not question:
            continue

        try:

            response = ask_agent(question)

            print()
            print("Assistant:", response)
            print()

        except Exception as e:

            print()
            print("Error:", e)
            print()

