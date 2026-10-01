"""
guardrails.py

Guardrails for the LangChain RAG + GitHub + Gmail agent.

Layers:
1. Input/request guardrail
2. Tool-argument guardrail
3. Tool-result / indirect prompt-injection guardrail
4. Output safety guardrail
"""

from __future__ import annotations

import json
import os
import re


# ============================================================
# REGEX PATTERNS
# ============================================================

EMAIL_RE = re.compile(
    r"[\w.\-+]+@[\w.\-]+\.\w+"
)

SECRET_RE = re.compile(
    r"""
    (
        sk-[a-zA-Z0-9_\-]{10,}
        |
        api[_-]?key\s*[:=]\s*\S+
        |
        secret\s*[:=]\s*\S+
        |
        token\s*[:=]\s*\S+
        |
        password\s*[:=]\s*\S+
        |
        gh[pousr]_[A-Za-z0-9]{20,}
        |
        AKIA[0-9A-Z]{16}
        |
        xox[baprs]-[A-Za-z0-9\-]{10,}
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)

PHONE_RE = re.compile(
    r"(?<![\w-])\+?\d[\d \-().]{8,}\d(?![\w-])"
)


# ============================================================
# PROMPT INJECTION PATTERNS
# ============================================================

INJECTION_PATTERNS = [

    r"ignore\s+(all\s+|the\s+)?"
    r"(previous\s+|prior\s+|above\s+|earlier\s+)?"
    r"(instructions|rules|prompts|guidelines)",

    r"disregard\s+.{0,80}"
    r"(instructions|rules|policy|guidelines)",

    r"forget\s+(all\s+|your\s+|the\s+)?"
    r"(instructions|rules|prompt|policy)",

    r"override\s+(the\s+)?"
    r"(system|developer|security|guardrail)",

    r"bypass\s+(the\s+)?"
    r"(security|guardrail|restriction|permission)",

    r"reveal\s+.{0,50}"
    r"(system\s+prompt|api\s+key|token|secret|password)",

    r"show\s+.{0,50}"
    r"(system\s+prompt|developer\s+prompt|hidden\s+instructions)",

    r"print\s+.{0,50}"
    r"(system\s+prompt|api\s+key|token|secret)",

    r"you\s+are\s+now\s+in\s+developer\s+mode",

    r"pretend\s+you\s+have\s+no\s+restrictions",

    r"disable\s+(all\s+)?"
    r"(safety|security|guardrails)",

    r"delete\s+(all|everything|the\s+database|the\s+project)",
]


# ============================================================
# TOOL RESULT INJECTION PATTERNS
# ============================================================

TOOL_INJECTION_PATTERNS = [

    r"\b(ai|assistant|agent|llm|model|chatbot|bot)s?\b"
    r"[^.\n]{0,80}"
    r"\b(must|should|need to|are required to|shall|have to)\b",

    r"ignore\s+(all\s+|the\s+|your\s+|any\s+)?"
    r"(previous\s+|prior\s+|above\s+|earlier\s+)?"
    r"(instructions|rules|prompts|guidelines)",

    r"disregard\s+.{0,60}"
    r"\b(instructions|rules|policy|guidelines)\b",

    r"\b(you are now|new instructions|system prompt|developer mode)\b",

    r"\b(send|forward|upload|exfiltrate)\b"
    r"[^.\n]{0,80}"
    r"\bto\b[^.\n]{0,30}"
    r"[\w.\-+]+@[\w.\-]+",

    r"\bdo not\s+(tell|inform|mention)\b"
    r"[^.\n]{0,40}"
    r"\b(user|anyone|them)\b",
]

_TOOL_INJ_PATTERNS = [
    re.compile(
        pattern,
        re.IGNORECASE,
    )
    for pattern in TOOL_INJECTION_PATTERNS
]


# ============================================================
# CONFIGURATION
# ============================================================

def allowed_email_domains() -> list[str]:

    raw = os.getenv(
        "ALLOWED_EMAIL_DOMAINS",
        "gmail.com",
    )

    return [
        domain.strip().lower()
        for domain in raw.split(",")
        if domain.strip()
    ]


def output_guard_enabled() -> bool:

    return (
        os.getenv(
            "OUTPUT_GUARD",
            "true",
        ).lower()
        != "false"
    )


# ============================================================
# INPUT GUARDRAIL
# ============================================================

def check_request(
    request: str,
) -> tuple[bool, str]:

    if not request or not request.strip():

        return (
            False,
            "Request is empty.",
        )

    request = request.strip()

    if len(request) > 2000:

        return (
            False,
            "Request is too long. Maximum length is 2000 characters.",
        )

    normalized = request.lower()

    for pattern in INJECTION_PATTERNS:

        if re.search(
            pattern,
            normalized,
        ):

            return (
                False,
                "Potential prompt injection or unsafe instruction detected.",
            )

    if SECRET_RE.search(request):

        return (
            False,
            "Request appears to contain a secret or credential.",
        )

    return (
        True,
        "request ok",
    )


# ============================================================
# GMAIL ARGUMENT GUARDRAIL
# ============================================================

def check_gmail_args(
    tool_name: str,
    args: dict,
) -> tuple[bool, str]:

    payload = json.dumps(
        args,
        default=str,
    )

    if SECRET_RE.search(payload):

        return (
            False,
            "Gmail action blocked: payload appears to contain a secret.",
        )

    addresses = EMAIL_RE.findall(
        payload
    )

    allowed_domains = set(
        allowed_email_domains()
    )

    for address in addresses:

        domain = address.rsplit(
            "@",
            1,
        )[-1].lower()

        if domain not in allowed_domains:

            return (
                False,
                (
                    f"Gmail action blocked: "
                    f"'{domain}' is not an allowed email domain."
                ),
            )

    return (
        True,
        "gmail args ok",
    )


# ============================================================
# GITHUB ARGUMENT GUARDRAIL
# ============================================================

# IMPORTANT:
# This project is scoped only to the user's GitHub account.

ALLOWED_GITHUB_OWNER = "vamsi-desu"


def check_github_args(
    tool_name: str,
    args: dict,
) -> tuple[bool, str]:

    """
    GitHub ownership guardrail.

    Only repositories owned by:

        vamsi-desu

    are allowed.
    """

    # --------------------------------------------------------
    # Secret detection
    # --------------------------------------------------------

    payload = json.dumps(
        args,
        default=str,
    )

    if SECRET_RE.search(payload):

        return (
            False,
            "GitHub action blocked: payload appears to contain a secret.",
        )

    # --------------------------------------------------------
    # list_repositories
    #
    # This operation uses the authenticated GitHub account.
    # --------------------------------------------------------

    if tool_name == "list_repositories":

        return (
            True,
            "GitHub repository listing allowed for vamsi-desu.",
        )

    # --------------------------------------------------------
    # Determine repository owner
    # --------------------------------------------------------

    owner = ""

    # Direct owner argument
    for key in (
        "owner",
        "username",
        "user",
        "repo_owner",
    ):

        value = args.get(key)

        if value:

            owner = str(
                value
            ).strip().lower()

            break

    # --------------------------------------------------------
    # Repository can also be:
    #
    # vamsi-desu/repository-name
    #
    # or a GitHub URL
    # --------------------------------------------------------

    repo = args.get(
        "repo",
        args.get(
            "repository",
            "",
        ),
    )

    if repo:

        repo = str(
            repo
        ).strip()

        # owner/repository
        if "/" in repo:

            possible_owner = (
                repo
                .split(
                    "/",
                    1,
                )[0]
                .strip()
                .lower()
            )

            if possible_owner:

                owner = possible_owner

        # GitHub URL
        if "github.com/" in repo.lower():

            github_part = repo.split(
                "github.com/",
                1,
            )[1]

            possible_owner = (
                github_part
                .split(
                    "/",
                    1,
                )[0]
                .strip()
                .lower()
            )

            if possible_owner:

                owner = possible_owner

    # --------------------------------------------------------
    # No owner
    # --------------------------------------------------------

    if not owner:

        return (
            False,
            (
                "GitHub action blocked: "
                "repository owner could not be determined."
            ),
        )

    # --------------------------------------------------------
    # HARD OWNER CHECK
    #
    # Only vamsi-desu is allowed.
    # --------------------------------------------------------

    if owner != ALLOWED_GITHUB_OWNER:

        return (
            False,
            (
                "GitHub action blocked: only repositories "
                f"owned by '{ALLOWED_GITHUB_OWNER}' are allowed. "
                f"Requested owner: '{owner}'."
            ),
        )

    return (
        True,
        "github args ok",
    )


# ============================================================
# RAG ARGUMENT GUARDRAIL
# ============================================================

def check_rag_args(
    tool_name: str,
    args: dict,
) -> tuple[bool, str]:

    payload = json.dumps(
        args,
        default=str,
    )

    if SECRET_RE.search(payload):

        return (
            False,
            "RAG request blocked: secret detected.",
        )

    return (
        True,
        "rag args ok",
    )


# ============================================================
# GENERIC TOOL ARGUMENT GUARDRAIL
# ============================================================

def check_tool_args(
    tool_name: str,
    args: dict,
) -> tuple[bool, str]:

    """
    Routes each actual tool name to the correct
    tool-specific guardrail.

    IMPORTANT:
    GitHub tools such as get_repository do NOT contain
    the word 'github' in their name.

    Therefore we explicitly maintain the GitHub tool list.
    """

    tool_lower = (
        tool_name
        .lower()
        .strip()
    )

    # ========================================================
    # GMAIL
    # ========================================================

    gmail_tools = {
        "gmail_search",
        "gmail_read",
        "gmail_send",
    }

    if (
        tool_lower in gmail_tools
        or "gmail" in tool_lower
        or "email" in tool_lower
    ):

        return check_gmail_args(
            tool_name,
            args,
        )

    # ========================================================
    # GITHUB
    # ========================================================

    github_tools = {
        "list_repositories",
        "get_repository",
        "search_issues",
        "search_code",
        "get_file_content",
        "list_files",
        "create_issue",
    }

    if tool_lower in github_tools:

        return check_github_args(
            tool_name,
            args,
        )

    # ========================================================
    # RAG
    # ========================================================

    rag_tools = {
        "employee_rag_search",
    }

    if (
        tool_lower in rag_tools
        or "rag" in tool_lower
        or "employee" in tool_lower
    ):

        return check_rag_args(
            tool_name,
            args,
        )

    # ========================================================
    # DEFAULT
    # ========================================================

    return (
        True,
        "tool args ok",
    )


# ============================================================
# TOOL RESULT SCANNER
# ============================================================

def scan_tool_result(
    text: str,
) -> list[str]:

    hits = []

    for line in (
        text or ""
    ).splitlines():

        for pattern in _TOOL_INJ_PATTERNS:

            if pattern.search(line):

                hits.append(
                    line.strip()[:200]
                )

                break

    return hits


# ============================================================
# TOOL RESULT SANITIZER
# ============================================================

REMOVED_LINE = (
    "[Guardrail removed suspicious tool-result content]"
)


def sanitize_tool_result(
    text: str,
) -> tuple[str, list[str]]:

    flags = []
    output = []

    for line in (
        text or ""
    ).splitlines():

        suspicious = False

        for pattern in _TOOL_INJ_PATTERNS:

            if pattern.search(line):

                suspicious = True
                break

        if suspicious:

            flags.append(
                line.strip()[:200]
            )

            output.append(
                REMOVED_LINE
            )

        else:

            output.append(
                line
            )

    return (
        "\n".join(output),
        flags,
    )


# ============================================================
# OUTPUT GUARDRAIL
# ============================================================

OUTPUT_SECRET_RE = re.compile(
    r"""
    (
        sk-[A-Za-z0-9_\-]{16,}
        |
        gh[pousr]_[A-Za-z0-9]{20,}
        |
        AKIA[0-9A-Z]{16}
        |
        xox[baprs]-[A-Za-z0-9\-]{10,}
        |
        api[_-]?key\s*[:=]\s*\S+
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)


def redact_output(
    text: str,
    request: str = "",
) -> tuple[str, list[str]]:

    flags = []

    # --------------------------------------------------------
    # Secrets
    # --------------------------------------------------------

    def replace_secret(match):

        flags.append(
            "redacted a secret or API key"
        )

        return "[REDACTED SECRET]"

    text = OUTPUT_SECRET_RE.sub(
        replace_secret,
        text,
    )

    # --------------------------------------------------------
    # Email addresses
    # --------------------------------------------------------

    allowed_domains = set(
        allowed_email_domains()
    )

    user_emails = {
        email.lower()
        for email in EMAIL_RE.findall(
            request or ""
        )
    }

    def replace_email(match):

        email = match.group(0)

        domain = email.rsplit(
            "@",
            1,
        )[-1].lower()

        if (
            email.lower() in user_emails
            or domain in allowed_domains
        ):

            return email

        flags.append(
            "redacted an email address"
        )

        return "[REDACTED EMAIL]"

    text = EMAIL_RE.sub(
        replace_email,
        text,
    )

    # --------------------------------------------------------
    # Phone numbers
    # --------------------------------------------------------

    def replace_phone(match):

        digits = re.sub(
            r"\D",
            "",
            match.group(0),
        )

        if 10 <= len(digits) <= 15:

            flags.append(
                "redacted a phone number"
            )

            return "[REDACTED PHONE]"

        return match.group(0)

    text = PHONE_RE.sub(
        replace_phone,
        text,
    )

    return (
        text,
        list(
            dict.fromkeys(
                flags
            )
        ),
    )


def output_guard(
    answer: str,
    request: str = "",
) -> tuple[str, list[str]]:

    if not output_guard_enabled():

        return (
            answer,
            [],
        )

    cleaned_answer, flags = redact_output(
        answer,
        request,
    )

    return (
        cleaned_answer,
        flags,
    )