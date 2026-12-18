import datetime
import pathlib

import pytest
from google.auth.exceptions import RefreshError
from google.oauth2.credentials import Credentials

from python_tutorial.googlesheet_api import googlesheet_credentials

SCOPES = ['https://www.googleapis.com/auth/spreadsheets']


@pytest.fixture
def module():
    return googlesheet_credentials


def make_credentials(token, expiry):
    return Credentials(token=token, refresh_token='refresh', token_uri='https://example.invalid/token',
                       client_id='id', client_secret='secret', scopes=SCOPES, expiry=expiry)


def now():
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)  # google-auth uses naive UTC


def store(path, credentials):
    path.write_text(credentials.to_json())


def no_sign_in(*args):
    raise AssertionError('must not sign in')


def test_valid_stored_token_is_used(module, tmp_path, monkeypatch):
    token_file = tmp_path / 'token.json'
    store(token_file, make_credentials('good', now() + datetime.timedelta(hours=1)))
    monkeypatch.setattr(module, '_sign_in', no_sign_in)

    credentials = module.get_credentials(tmp_path / 'client_secret.json', token_file)

    assert credentials.token == 'good'


def test_expired_token_is_refreshed_and_stored(module, tmp_path, monkeypatch):
    token_file = tmp_path / 'token.json'
    store(token_file, make_credentials('old', now() - datetime.timedelta(hours=1)))
    monkeypatch.setattr(module, '_sign_in', no_sign_in)

    def refresh(self, request):
        self.token = 'new'
        self.expiry = now() + datetime.timedelta(hours=1)

    monkeypatch.setattr(Credentials, 'refresh', refresh)

    credentials = module.get_credentials(tmp_path / 'client_secret.json', token_file)

    assert credentials.token == 'new'
    assert '"new"' in token_file.read_text()


def test_failed_refresh_signs_in_again(module, tmp_path, monkeypatch):
    token_file = tmp_path / 'token.json'
    store(token_file, make_credentials('old', now() - datetime.timedelta(hours=1)))

    def refresh(self, request):
        raise RefreshError('revoked')

    monkeypatch.setattr(Credentials, 'refresh', refresh)
    signed_in = make_credentials('signed-in', now() + datetime.timedelta(hours=1))
    secret_file = tmp_path / 'client_secret.json'
    monkeypatch.setattr(module, '_sign_in', lambda path: signed_in if path == secret_file else None)

    credentials = module.get_credentials(secret_file, token_file)

    assert credentials is signed_in
    assert '"signed-in"' in token_file.read_text()


def test_no_token_signs_in(module, tmp_path, monkeypatch):
    signed_in = make_credentials('signed-in', now() + datetime.timedelta(hours=1))
    monkeypatch.setattr(module, '_sign_in', lambda path: signed_in)
    token_file = tmp_path / 'token.json'

    assert module.get_credentials(tmp_path / 'client_secret.json', token_file) is signed_in
    assert token_file.exists()


@pytest.mark.parametrize('existing', [False, True])
def test_stored_token_is_private(module, tmp_path, monkeypatch, existing):
    token_file = tmp_path / 'token.json'
    if existing:
        token_file.write_text('{}')
        token_file.chmod(0o644)
    signed_in = make_credentials('signed-in', now() + datetime.timedelta(hours=1))
    monkeypatch.setattr(module, '_sign_in', lambda path: signed_in)

    module.get_credentials(tmp_path / 'client_secret.json', token_file)

    assert token_file.stat().st_mode & 0o777 == 0o600


def test_credentials_are_outside_the_package(module):
    package = pathlib.Path(module.__file__).resolve().parent.parent
    for path in (module.CLIENT_SECRET_FILE, module.TOKEN_FILE):
        assert not path.is_relative_to(package)
        assert not path.is_relative_to(package.parent)  # nothing under src/


def test_token_directory_is_created(module, tmp_path, monkeypatch):
    signed_in = make_credentials('signed-in', now() + datetime.timedelta(hours=1))
    monkeypatch.setattr(module, '_sign_in', lambda path: signed_in)
    token_file = tmp_path / 'credentials' / 'token.json'

    module.get_credentials(tmp_path / 'client_secret.json', token_file)

    assert token_file.stat().st_mode & 0o777 == 0o600
