from python_tutorial.googlesheet_api import common, googlesheet_credentials


def main(argv=None):
    """Shows basic usage of the Sheets API.
    Creates a Sheets API service object and prints the names and majors of
    students in a sample spreadsheet:
    https://docs.google.com/spreadsheets/d/${spreadsheet_id}/edit
    """
    args = common.parse_args(main.__doc__, argv, range_name='Sheet1!A47:C49')
    service = googlesheet_credentials.build_service()

    spreadsheet_id = args.spreadsheet
    range_name = args.range

    values = [
        ['A1', 'B1', 'C1'],
        ['A2', 'B2', 'C2'],
        ['A3', 'B3', 'C3']
    ]
    value_input_option = 'USER_ENTERED'
    body = {
        'values': values
    }

    result = service.spreadsheets().values().append(
        spreadsheetId=spreadsheet_id, range=range_name,
        valueInputOption=value_input_option, body=body).execute()
    print('{0} cells updated.'.format(result
                                      .get('updates')
                                      .get('updatedCells')))


if __name__ == '__main__':
    main()
