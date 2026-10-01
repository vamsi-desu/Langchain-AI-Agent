from langchain_core.tools import tool

from rag.retriever import get_retriever


# Create the retriever once.
retriever = get_retriever()


@tool
def employee_rag_search(query: str) -> str:
    """
    Search the employee knowledge base using semantic retrieval.

    Use this tool when the user asks questions about employees,
    employee details, departments, positions, locations, managers,
    salaries, joining dates, email addresses, phone numbers, or status.
    """

    documents = retriever.invoke(query)

    if not documents:
        return "No relevant employee information was found."

    results = []

    for document in documents:

        results.append(
            document.page_content
        )

    return "\n\n---\n\n".join(results)