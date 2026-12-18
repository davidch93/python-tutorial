from python_tutorial.googlesheet_api import common, googlesheet_credentials


def main(argv=None):
    """Shows basic usage of the Sheets API.
    Creates a Sheets API service object and prints the names and majors of
    students in a sample spreadsheet:
    https://docs.google.com/spreadsheets/d/${spreadsheet_id}/edit
    """
    args = common.parse_args(main.__doc__, argv, range_names=['Sheet1!A47:C49'])
    service = googlesheet_credentials.build_service()

    spreadsheet_id = args.spreadsheet

    values = [
        ['A1', 'B1', 'C1'],
        ['A2', 'B2', 'C2'],
        ['A3', 'B3', 'C3']
    ]
    # The same values go to each range.
    data = [{'range': range_name, 'values': values} for range_name in args.ranges]

    value_input_option = 'USER_ENTERED'
    body = {
        'valueInputOption': value_input_option,
        'data': data
    }

    result = service.spreadsheets().values().batchUpdate(
        spreadsheetId=spreadsheet_id, body=body).execute()
    print('Total {0} cells updated.'.format(result.get('totalUpdatedCells')))


if __name__ == '__main__':
    main()
