from pathlib import Path
import re

from dotenv import load_dotenv

from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_pymupdf4llm import PyMuPDF4LLMLoader


# ============================================================
# ENVIRONMENT
# ============================================================

load_dotenv()


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

SAMPLE_DOCS_DIR = BASE_DIR / "sample_docs"

VECTORSTORE_DIR = BASE_DIR / "chroma_db"


# ============================================================
# FIND PDF
# ============================================================

def find_pdf():

    pdf_files = list(
        SAMPLE_DOCS_DIR.glob("*.pdf")
    )

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF found in: {SAMPLE_DOCS_DIR}"
        )

    if len(pdf_files) > 1:

        print("Multiple PDF files found:")

        for pdf in pdf_files:
            print(f" - {pdf.name}")

        raise ValueError(
            "Keep only one employee PDF in sample_docs."
        )

    return pdf_files[0]


# ============================================================
# LOAD PDF
# ============================================================

def load_pdf():

    pdf_path = find_pdf()

    print(
        f"Loading PDF: {pdf_path.name}"
    )

    loader = PyMuPDF4LLMLoader(
        file_path=str(pdf_path),
        mode="page",
    )

    documents = loader.load()

    print(
        f"Loaded {len(documents)} pages."
    )

    return documents


# ============================================================
# CLEAN CELL
# ============================================================

def clean_cell(value):

    # Remove markdown bold
    value = re.sub(
        r"\*\*",
        "",
        value,
    )

    # Remove HTML breaks
    value = re.sub(
        r"<br\s*/?>",
        " ",
        value,
        flags=re.IGNORECASE,
    )

    # Remove extra whitespace
    value = re.sub(
        r"\s+",
        " ",
        value,
    )

    return value.strip()


# ============================================================
# PARSE MARKDOWN TABLE
# ============================================================

def parse_table_rows(text):

    rows = []

    for line in text.splitlines():

        line = line.strip()

        # We only care about markdown table rows
        if not line.startswith("|"):
            continue

        # Remove first and last |
        line = line.strip("|")

        cells = [
            clean_cell(cell)
            for cell in line.split("|")
        ]

        # Remove empty cells
        cells = [
            cell
            for cell in cells
            if cell
        ]

        if not cells:
            continue

        rows.append(cells)

    return rows


# ============================================================
# CHECK EMPLOYEE ROW
# ============================================================

def is_employee_row(row):

    if not row:
        return False

    employee_id = row[0].strip()

    return bool(
        re.fullmatch(
            r"EMP\d{3}",
            employee_id,
            re.IGNORECASE,
        )
    )


# ============================================================
# CREATE EMPLOYEE DOCUMENTS
# ============================================================

def create_employee_documents():

    pdf_documents = load_pdf()

    employee_documents = []

    for page_document in pdf_documents:

        rows = parse_table_rows(
            page_document.page_content
        )

        for row in rows:

            if not is_employee_row(row):
                continue

            # ------------------------------------------------
            # Expected columns
            #
            # 0  Employee ID
            # 1  Name
            # 2  Department
            # 3  Position
            # 4  Email
            # 5  Phone
            # 6  Hire Date
            # 7  Salary
            # 8  Location
            # 9  Manager
            # 10 Status
            # ------------------------------------------------

            if len(row) < 11:
                print(
                    f"Skipping incomplete row: {row}"
                )
                continue

            employee_id = row[0]
            name = row[1]
            department = row[2]
            position = row[3]
            email = row[4]
            phone = row[5]
            hire_date = row[6]
            salary = row[7]
            location = row[8]
            manager = row[9]
            status = row[10]

            # ------------------------------------------------
            # Create clean employee content
            # ------------------------------------------------

            content = (
                f"Employee ID: {employee_id}\n"
                f"Name: {name}\n"
                f"Department: {department}\n"
                f"Position: {position}\n"
                f"Email: {email}\n"
                f"Phone: {phone}\n"
                f"Hire Date: {hire_date}\n"
                f"Salary: {salary}\n"
                f"Location: {location}\n"
                f"Manager: {manager}\n"
                f"Status: {status}"
            )

            # ------------------------------------------------
            # Metadata
            # ------------------------------------------------

            metadata = {
                "employee_id": employee_id,
                "name": name,
                "department": department,
                "position": position,
                "email": email,
                "phone": phone,
                "hire_date": hire_date,
                "salary": salary,
                "location": location,
                "manager": manager,
                "status": status,
                "page": page_document.metadata.get(
                    "page",
                    0,
                ),
                "source": "employee_pdf",
            }

            document = Document(
                page_content=content,
                metadata=metadata,
            )

            employee_documents.append(
                document
            )

    print(
        f"Created {len(employee_documents)} employee documents."
    )

    return employee_documents


# ============================================================
# EMBEDDINGS
# ============================================================

def create_embeddings():

    return OpenAIEmbeddings(
        model="text-embedding-3-small"
    )


# ============================================================
# CREATE VECTOR STORE
# ============================================================

def create_vectorstore():

    print()
    print("=" * 60)
    print("Creating Employee RAG Vector Store")
    print("=" * 60)

    documents = create_employee_documents()

    if not documents:

        raise ValueError(
            "No employee records were extracted."
        )

    embeddings = create_embeddings()

    vectorstore = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        persist_directory=str(
            VECTORSTORE_DIR
        ),
        collection_name="employee_rag",
    )

    print()
    print(
        "Vector store created successfully."
    )

    print(
        f"Indexed {len(documents)} employees."
    )

    return vectorstore


# ============================================================
# LOAD VECTOR STORE
# ============================================================

def load_vectorstore():

    embeddings = create_embeddings()

    return Chroma(
        collection_name="employee_rag",
        embedding_function=embeddings,
        persist_directory=str(
            VECTORSTORE_DIR
        ),
    )


# ============================================================
# GET RETRIEVER
# ============================================================

def get_retriever():

    if not VECTORSTORE_DIR.exists():

        vectorstore = create_vectorstore()

    else:

        vectorstore = load_vectorstore()

    return vectorstore.as_retriever(
        search_kwargs={
            "k": 3
        }
    )


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    print()
    print("=" * 60)
    print("             EMPLOYEE RAG")
    print("=" * 60)
    print()

    retriever = get_retriever()

    print()
    print("Retriever is ready.")
    print("Type 'exit' to stop.")
    print()

    while True:

        question = input(
            "Question: "
        ).strip()

        if question.lower() in {
            "exit",
            "quit",
        }:

            print("Exiting...")
            break

        if not question:
            continue

        documents = retriever.invoke(
            question
        )

        print()
        print(
            f"Retrieved {len(documents)} employees:"
        )
        print()

        for index, document in enumerate(
            documents,
            start=1,
        ):

            print("-" * 60)

            print(
                f"Result {index}"
            )

            print("-" * 60)

            print(
                document.page_content
            )

            print()

            print(
                "Metadata:",
                document.metadata,
            )

            print()