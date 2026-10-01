import base64
from email.mime.text import MIMEText

from googleapiclient.discovery import build
from langchain_core.tools import tool

from tools.gmail.gmail_auth import get_gmail_credentials


# ============================================================
# GMAIL SERVICE
# ============================================================

def get_gmail_service():

    credentials = get_gmail_credentials()

    return build(
        "gmail",
        "v1",
        credentials=credentials,
    )


# ============================================================
# SEARCH EMAILS
# ============================================================

@tool
def gmail_search(query: str, max_results: int = 10) -> str:
    """
    Search emails in Gmail.

    Examples:
        from:example@gmail.com
        subject:meeting
        is:unread
        newer_than:7d
    """

    service = get_gmail_service()

    response = (
        service.users()
        .messages()
        .list(
            userId="me",
            q=query,
            maxResults=max_results,
        )
        .execute()
    )

    messages = response.get("messages", [])

    if not messages:
        return "No emails found."

    results = []

    for message in messages:

        message_id = message["id"]

        email = (
            service.users()
            .messages()
            .get(
                userId="me",
                id=message_id,
                format="metadata",
                metadataHeaders=[
                    "From",
                    "To",
                    "Subject",
                    "Date",
                ],
            )
            .execute()
        )

        headers = email.get(
            "payload",
            {},
        ).get(
            "headers",
            [],
        )

        header_data = {}

        for header in headers:
            header_data[header["name"]] = header["value"]

        results.append(
            f"Message ID: {message_id}\n"
            f"From: {header_data.get('From', '')}\n"
            f"To: {header_data.get('To', '')}\n"
            f"Subject: {header_data.get('Subject', '')}\n"
            f"Date: {header_data.get('Date', '')}"
        )

    return "\n\n---\n\n".join(results)


# ============================================================
# READ EMAIL
# ============================================================

@tool
def gmail_read(message_id: str) -> str:
    """
    Read a Gmail message using its message ID.
    """

    service = get_gmail_service()

    message = (
        service.users()
        .messages()
        .get(
            userId="me",
            id=message_id,
            format="full",
        )
        .execute()
    )

    payload = message.get(
        "payload",
        {},
    )

    headers = payload.get(
        "headers",
        [],
    )

    header_data = {}

    for header in headers:
        header_data[header["name"]] = header["value"]

    body = extract_email_body(payload)

    return (
        f"Message ID: {message_id}\n"
        f"From: {header_data.get('From', '')}\n"
        f"To: {header_data.get('To', '')}\n"
        f"Subject: {header_data.get('Subject', '')}\n"
        f"Date: {header_data.get('Date', '')}\n\n"
        f"Body:\n{body}"
    )


# ============================================================
# EXTRACT EMAIL BODY
# ============================================================

def extract_email_body(payload):

    body_data = (
        payload.get("body", {})
        .get("data")
    )

    if body_data:
        return decode_body(body_data)

    parts = payload.get("parts", [])

    for part in parts:

        mime_type = part.get(
            "mimeType",
            "",
        )

        if mime_type == "text/plain":

            data = (
                part.get("body", {})
                .get("data")
            )

            if data:
                return decode_body(data)

        if "parts" in part:

            result = extract_email_body(part)

            if result:
                return result

    return "[No plain-text body found]"


# ============================================================
# DECODE EMAIL BODY
# ============================================================

def decode_body(data):

    decoded = base64.urlsafe_b64decode(
        data.encode("UTF-8")
    )

    return decoded.decode(
        "UTF-8",
        errors="replace",
    )


# ============================================================
# SEND EMAIL
# ============================================================

@tool
def gmail_send(
    to: str,
    subject: str,
    body: str,
) -> str:
    """
    Send an email through Gmail.

    Use only when the user explicitly asks to send an email.
    """

    service = get_gmail_service()

    message = MIMEText(
        body,
        "plain",
        "utf-8",
    )

    message["To"] = to
    message["Subject"] = subject

    encoded_message = base64.urlsafe_b64encode(
        message.as_bytes()
    ).decode()

    send_request = {
        "raw": encoded_message
    }

    result = (
        service.users()
        .messages()
        .send(
            userId="me",
            body=send_request,
        )
        .execute()
    )

    return (
        "Email sent successfully.\n"
        f"Message ID: {result.get('id', 'unknown')}"
    )


# ============================================================
# GMAIL TOOL LIST
# ============================================================

gmail_tools = [
    gmail_search,
    gmail_read,
    gmail_send,
]