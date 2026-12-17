import pathlib

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient import discovery

SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
HERE = pathlib.Path(__file__).resolve().parent
CLIENT_SECRET_FILE = HERE / 'client_secret.json'
TOKEN_FILE = HERE / 'token.json'
DISCOVERY_URL = 'https://sheets.googleapis.com/$discovery/rest?version=v4'


def _sign_in(client_secret_file):
    """Sign in once in the browser."""
    flow = InstalledAppFlow.from_client_secrets_file(str(client_secret_file), SCOPES)
    return flow.run_local_server(port=0)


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
    token_file.write_text(credentials.to_json())
    print('Storing credentials to ' + str(token_file))
    return credentials


def build_service():
    """Build the Sheets API service for the signed-in user."""
    return discovery.build('sheets', 'v4', credentials=get_credentials(), discoveryServiceUrl=DISCOVERY_URL)
