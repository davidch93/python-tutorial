from python_tutorial.googlesheet_api import common, googlesheet_credentials


def main(argv=None):
    """Shows basic usage of the Sheets API.
    The formulas refer to rows 47-49, so they are right only for a range that starts at row 47 (the default).
    Creates a Sheets API service object and prints the names and majors of
    students in a sample spreadsheet:
    https://docs.google.com/spreadsheets/d/${spreadsheet_id}/edit
    """
    args = common.parse_args(main.__doc__, argv, range_name='Sheet1!A47:D49')
    service = googlesheet_credentials.build_service()

    spreadsheet_id = args.spreadsheet
    range_name = args.range

    values = [
        ['A1', 100, 400, '=ABS(B47-C47)'],
        ['A2', 200, 100, '=ABS(B48-C48)'],
        ['A3', 300, 500, '=ABS(B49-C49)']
    ]
    value_input_option = 'USER_ENTERED'
    body = {
        'values': values
    }

    result = service.spreadsheets().values().update(
        spreadsheetId=spreadsheet_id, range=range_name,
        valueInputOption=value_input_option, body=body).execute()
    print('{0} cells updated.'.format(result.get('updatedCells')))


if __name__ == '__main__':
    main()
