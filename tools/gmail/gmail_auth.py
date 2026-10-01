from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow


BASE_DIR = Path(__file__).resolve().parents[2]

CREDENTIALS_FILE = (
    BASE_DIR / "config" / "gmail_credentials.json"
)

TOKEN_FILE = BASE_DIR / "token.json"


SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
]


def get_gmail_credentials():
    """
    Get Gmail OAuth credentials.

    First run:
        Opens the browser for Google OAuth.

    Later runs:
        Reuses token.json.
    """

    credentials = None

    # --------------------------------------------------------
    # Load existing token
    # --------------------------------------------------------

    if TOKEN_FILE.exists():

        credentials = Credentials.from_authorized_user_file(
            str(TOKEN_FILE),
            SCOPES,
        )

    # --------------------------------------------------------
    # Refresh expired token
    # --------------------------------------------------------

    if credentials and credentials.expired:

        if credentials.refresh_token:

            credentials.refresh(
                Request()
            )

    # --------------------------------------------------------
    # First-time OAuth login
    # --------------------------------------------------------

    if not credentials or not credentials.valid:

        if not CREDENTIALS_FILE.exists():

            raise FileNotFoundError(
                f"Gmail OAuth credentials not found:\n"
                f"{CREDENTIALS_FILE}\n\n"
                "Download the OAuth client JSON from "
                "Google Cloud Console and place it there."
            )

        flow = InstalledAppFlow.from_client_secrets_file(
            str(CREDENTIALS_FILE),
            SCOPES,
        )

        credentials = flow.run_local_server(
            port=0
        )

        # Save token for future runs
        TOKEN_FILE.write_text(
            credentials.to_json(),
            encoding="utf-8",
        )

    return credentials