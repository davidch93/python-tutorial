from python_tutorial.googlesheet_api import common, googlesheet_credentials


def main(argv=None):
    """Shows basic usage of the Sheets API.
    Creates a Sheets API service object and prints the names and majors of
    students in a sample spreadsheet:
    https://docs.google.com/spreadsheets/d/${spreadsheet_id}/edit
    """
    args = common.parse_args(main.__doc__, argv, range_name='Sheet1!A4:E14')
    service = googlesheet_credentials.build_service()

    spreadsheet_id = args.spreadsheet
    range_name = args.range
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id, range=range_name).execute()
    values = result.get('values')

    if not values:
        print('No data found.')
    else:
        for row in values:
            # Print columns A, B, C. The API leaves out empty trailing cells, so pad the row.
            a, b, c = (row + ['', '', ''])[:3]
            print('{0}, {1}, {2}'.format(a, b, c))


if __name__ == '__main__':
    main()
