import base64
from email.mime.text import MIMEText

from mcp.server.fastmcp import FastMCP

from tools.gmail.gmail_auth import get_gmail_credentials

from googleapiclient.discovery import build


# ============================================================
# MCP SERVER
# ============================================================

mcp = FastMCP("Gmail MCP Server")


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

@mcp.tool()
def search_emails(
    query: str,
    max_results: int = 10,
) -> str:
    """
    Search Gmail messages using a Gmail search query.

    Examples:
        from:someone@gmail.com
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

    messages = response.get(
        "messages",
        [],
    )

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

            header_data[
                header["name"]
            ] = header["value"]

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

@mcp.tool()
def read_email(
    message_id: str,
) -> str:
    """
    Read the contents of a Gmail message.

    Use the message ID returned by search_emails.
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

        header_data[
            header["name"]
        ] = header["value"]

    body = extract_email_body(
        payload
    )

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

    # --------------------------------------------------------
    # Simple email
    # --------------------------------------------------------

    body_data = payload.get(
        "body",
        {},
    ).get(
        "data"
    )

    if body_data:

        return decode_body(
            body_data
        )

    # --------------------------------------------------------
    # Multipart email
    # --------------------------------------------------------

    parts = payload.get(
        "parts",
        [],
    )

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

                return decode_body(
                    data
                )

        # Nested multipart
        if "parts" in part:

            result = extract_email_body(
                part
            )

            if result:

                return result

    return "[No plain-text body found]"


# ============================================================
# DECODE BODY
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

@mcp.tool()
def send_email(
    to: str,
    subject: str,
    body: str,
) -> str:
    """
    Send an email through Gmail.

    Parameters:
        to: Recipient email address
        subject: Email subject
        body: Plain-text email body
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
# RUN MCP SERVER
# ============================================================

if __name__ == "__main__":

    mcp.run(
        transport="stdio"
    )