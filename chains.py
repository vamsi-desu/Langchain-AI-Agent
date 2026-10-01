"""
chains.py — LCEL chains for the LangChain project.

This file demonstrates LangChain Expression Language (LCEL).

LCEL uses the pipe operator:

    prompt | model | output_parser

The project uses two approaches:

1. LCEL chains
   - Fixed and predictable workflows.
   - Summarization
   - Bug classification

2. LangChain Agent
   - Dynamic workflow.
   - Decides which tools to use at runtime.
   - RAG
   - GitHub
   - Gmail

The chains in this file are intentionally simple because their
workflows are predictable.
"""

from __future__ import annotations

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from llm import llm


# ============================================================
# SUMMARIZATION CHAIN
# ============================================================

def build_summarize_chain():
    """
    Build an LCEL chain that summarizes text.

    Flow:

        Input text
            ↓
        Prompt
            ↓
        LLM
            ↓
        String parser
            ↓
        Summary
    """

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                (
                    "You are a concise summarization assistant. "
                    "Summarize the provided text in 2-3 sentences. "
                    "Keep only the important information."
                ),
            ),
            (
                "human",
                "Summarize the following text:\n\n{text}",
            ),
        ]
    )

    # LCEL PIPE
    chain = prompt | llm | StrOutputParser()

    return chain


# ============================================================
# BUG CLASSIFICATION CHAIN
# ============================================================

def build_classify_chain():
    """
    Build an LCEL chain that classifies a bug.

    Possible categories:

        Frontend
        Backend
        API
        Database
        Auth
        Other

    Flow:

        Bug report
            ↓
        Prompt
            ↓
        LLM
            ↓
        String parser
            ↓
        Category
    """

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                (
                    "Classify the bug into exactly one of these categories: "
                    "Frontend, Backend, API, Database, Auth, or Other. "
                    "Return only the category name."
                ),
            ),
            (
                "human",
                "{bug}",
            ),
        ]
    )

    # LCEL PIPE
    chain = prompt | llm | StrOutputParser()

    return chain


# ============================================================
# CONVENIENCE FUNCTIONS
# ============================================================

def summarize_text(text: str) -> str:
    """
    Run the summarization LCEL chain.
    """

    chain = build_summarize_chain()

    return chain.invoke(
        {
            "text": text,
        }
    )


def classify_bug(bug: str) -> str:
    """
    Run the bug classification LCEL chain.
    """

    chain = build_classify_chain()

    return chain.invoke(
        {
            "bug": bug,
        }
    )


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("LCEL CHAIN TEST")
    print("=" * 60)

    # -------------------------
    # Summarization test
    # -------------------------

    text = """
    The employee portal allows users to search employee information.
    Users can retrieve employee details such as name, department,
    position and location. The system uses RAG to retrieve relevant
    employee records from the employee database.
    """

    print("\n--- Summarization Chain ---")

    summary = summarize_text(text)

    print("Summary:")
    print(summary)

    # -------------------------
    # Classification test
    # -------------------------

    bug = """
    The login button is visible, but when the user clicks it,
    nothing happens on the webpage.
    """

    print("\n--- Classification Chain ---")

    category = classify_bug(bug)

    print("Bug category:")
    print(category)

    print("\n" + "=" * 60)
    print("LCEL TEST COMPLETED")
    print("=" * 60)

