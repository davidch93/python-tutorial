# GoogleSheet API Tutorial
Python command-line application that makes requests to the Google Sheets API.

## Basic Knowledge
1. [Quickstart](https://developers.google.com/sheets/api/quickstart/python)
2. [Reading & Writing Cell Values](https://developers.google.com/sheets/api/guides/values)
3. [Samples GoogleSheet API](https://developers.google.com/sheets/api/samples/)


## Run a script
Put the credential files in `credentials/` at the repository root as the root `README.md` describes, then run a script from the repository
root. The spreadsheet is the first argument, as an ID or as the full URL copied from the browser:
```sh
uv run python -m python_tutorial.googlesheet_api.read_single_range <spreadsheet>
uv run python -m python_tutorial.googlesheet_api.read_single_range <spreadsheet> 'Sheet1!A1:C3'
```
A script started without its spreadsheet says what is missing and exits with 2, before it signs in.

| Script | Arguments after the spreadsheet |
| --- | --- |
| `read_single_range`, `write_single_range`, `write_single_range_with_columns_dimension`, `write_with_formula`, `append_value` | an optional range; the default is the one the script used before |
| `read_multiple_ranges`, `write_multiple_ranges` | optional ranges, one or more (two by default for `read_multiple_ranges`) (`write_multiple_ranges` writes the same values to each) |
| `conditional_format`, `date_format`, `edit_cell_borders` | an optional `sheetId` (default 0) |

`create_googlesheet_with_service_account` has no spreadsheet argument. It takes the title of the new sheet, and shares
it only with the addresses given as `--writer` and `--reader`, each of which can be repeated:
```sh
uv run python -m python_tutorial.googlesheet_api.create_googlesheet_with_service_account 'My sheet' \
  --writer a@example.com --writer b@example.com --reader c@example.com
```

`common.py` holds what the scripts share: the command line and the spreadsheet argument.

## Tests
`tests/test_googlesheet_api.py` runs each script's `main` against the real `googleapiclient` with a fake HTTP layer,
and checks the requests it sends. It needs no network and no credentials.

`write_with_formula` writes formulas that refer to rows 47-49, so they are right only for a range that starts at
row 47, the default. `read_single_range` and `read_multiple_ranges` print the first three and the first two columns.
