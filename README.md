# Python Tutorial
Tutorial project with Python 3.

## Introduction
Python is a general-purpose interpreted, interactive, object-oriented, and high-level programming language. It was created by Guido van Rossum during 1985- 1990. Like Perl, Python source code is also available under the GNU General Public License (GPL). This tutorial gives enough understanding on Python programming language.
1. [Basic Tutorial](https://www.tutorialspoint.com/python/)
2. [Style Guide for Python Code](https://www.python.org/dev/peps/pep-0008/)

## Examples
Each folder is a topic with small scripts.

| Folder | Shows |
| --- | --- |
| `concurrent-future` | `concurrent.futures`: thread and process pools, and waiting for results |
| `csv` | Reading and writing CSV files with the `csv` module |
| `db-api` | Connecting to Presto through the DB-API |
| `googlesheet-api` | Reading and writing Google Sheets with the Sheets API |

## Running
Run an example from the repository root, for example `python3 csv/simple_operation.py`. Scripts with third-party
packages need `pip install -r requirements.txt` first.

The Google Sheets scripts need credentials that are not in the repository (they are git-ignored). Put each file in
`googlesheet-api/`:

- `client_secret.json`: an OAuth client ID of type "Desktop app", downloaded from the Google Cloud console
  (APIs & Services, Credentials). The first run opens the browser to sign in and stores the token in `token.json`.
  Later runs use that token and refresh it when it has expired. If the refresh fails, you sign in again.
- `key-file.json`: a service account key (JSON), used by `create_googlesheet_with_service_account.py`.

Run the check with `./check`. It needs Docker. It compiles every script and runs the tests in `tests/` on Python 3.13.
CI runs the same check on pushes to `master` and on pull requests.
