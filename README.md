# Python Tutorial
Tutorial project with Python 3.

## Introduction
Python is a general-purpose interpreted, interactive, object-oriented, and high-level programming language. It was created by Guido van Rossum during 1985- 1990. Like Perl, Python source code is also available under the GNU General Public License (GPL). This tutorial gives enough understanding on Python programming language.
1. [Basic Tutorial](https://www.tutorialspoint.com/python/)
2. [Style Guide for Python Code](https://www.python.org/dev/peps/pep-0008/)

## Examples
The examples are one package, `python_tutorial`, in `src/`. Each topic is a subpackage with small scripts.

| Package | Shows |
| --- | --- |
| `python_tutorial.concurrent_future` | `concurrent.futures`: thread and process pools, and waiting for results |
| `python_tutorial.csv_io` | Reading and writing CSV files with the `csv` module |
| `python_tutorial.db_api` | Connecting to Trino through the DB-API |
| `python_tutorial.googlesheet_api` | Reading and writing Google Sheets with the Sheets API |

## Running
The project uses [uv](https://docs.astral.sh/uv/). It reads the Python version from `.python-version` and installs
the locked dependencies into `.venv` on the first `uv run`. Run an example from the repository root as a module, for
example:

```sh
uv run python -m python_tutorial.csv_io.simple_operation
uv run python -m python_tutorial.concurrent_future.threadpoolexecutor_example
uv run python -m python_tutorial.googlesheet_api.read_single_range <spreadsheet ID or URL> [range]
```

The Google Sheets scripts need credentials that are not in the repository (`credentials/` is git-ignored). Put each
file in `credentials/` at the repository root, next to `pyproject.toml` and not under `src/`, so that no build can pack
them (create the folder with `mkdir credentials`):

- `credentials/client_secret.json`: an OAuth client ID of type "Desktop app", downloaded from the Google Cloud console
  (APIs & Services, Credentials). The first run opens the browser to sign in and stores the token in
  `credentials/token.json` (mode 0600). Later runs use that token and refresh it when it has expired. If the refresh
  fails, you sign in again.
- `credentials/key-file.json`: a service account key (JSON), used by `create_googlesheet_with_service_account`. See
  `src/python_tutorial/googlesheet_api/README.md` for the arguments of each script.

Run the check with `./check`. It needs Docker. It runs `uv sync --locked` and the tests in `tests/` on Python 3.13 in
a container. CI runs the same check on pushes to `master` and on pull requests.

Add a dependency with `uv add <package>` (or `uv add --dev <package>` for a test tool) and commit `pyproject.toml`
and `uv.lock`.
