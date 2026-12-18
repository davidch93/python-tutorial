import os
import pathlib

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient import discovery

SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
# Credentials live in `credentials/` at the repository root, outside `src/`, so that no build can pack them.
CREDENTIALS_DIR = pathlib.Path(__file__).resolve().parents[3] / 'credentials'
CLIENT_SECRET_FILE = CREDENTIALS_DIR / 'client_secret.json'
TOKEN_FILE = CREDENTIALS_DIR / 'token.json'
DISCOVERY_URL = 'https://sheets.googleapis.com/$discovery/rest?version=v4'


def _sign_in(client_secret_file):
    """Sign in once in the browser."""
    flow = InstalledAppFlow.from_client_secrets_file(str(client_secret_file), SCOPES)
    return flow.run_local_server(port=0)


def _store(token_file, credentials):
    """Write the token readable by the owner only, also when the file already exists with a wider mode."""
    pathlib.Path(token_file).parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(token_file, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as f:
        os.fchmod(f.fileno(), 0o600)
        f.write(credentials.to_json())


def get_credentials(client_secret_file=CLIENT_SECRET_FILE, token_file=TOKEN_FILE):
    """Return valid user credentials.

    Uses the stored token, refreshes it when it has expired, and signs in again in the browser when there is no
    token or the refresh fails. The token is stored in `token_file`.
    """
    token_file = pathlib.Path(token_file)
    credentials = None
    if token_file.exists():
        try:
            credentials = Credentials.from_authorized_user_file(str(token_file), SCOPES)
        except ValueError:  # unreadable or in an old format
            credentials = None

    if credentials and credentials.valid:
        return credentials

    if credentials and credentials.expired and credentials.refresh_token:
        try:
            credentials.refresh(Request())
        except RefreshError:
            credentials = None
    else:
        credentials = None

    if credentials is None:
        credentials = _sign_in(client_secret_file)
    _store(token_file, credentials)
    print('Storing credentials to ' + str(token_file))
    return credentials


def build_service():
    """Build the Sheets API service for the signed-in user."""
    return discovery.build('sheets', 'v4', credentials=get_credentials(), discoveryServiceUrl=DISCOVERY_URL)
