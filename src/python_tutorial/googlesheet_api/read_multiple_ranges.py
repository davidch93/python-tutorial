from python_tutorial.googlesheet_api import common, googlesheet_credentials


def main(argv=None):
    """Shows basic usage of the Sheets API.
    Creates a Sheets API service object and prints the names and majors of
    students in a sample spreadsheet:
    https://docs.google.com/spreadsheets/d/${spreadsheet_id}/edit
    """
    args = common.parse_args(main.__doc__, argv, range_names=['Sheet1!A4:C18', 'Sheet1!A20:C45'])
    service = googlesheet_credentials.build_service()

    spreadsheet_id = args.spreadsheet
    range_name = args.ranges
    result = service.spreadsheets().values().batchGet(
        spreadsheetId=spreadsheet_id, ranges=range_name).execute()
    value_ranges = result.get('valueRanges')

    if not value_ranges:
        print('No data found.')
    else:
        for valueRange in value_ranges:
            print('-----Value Range: {0}'.format(valueRange))
            # A range without data has no 'values', and the API leaves out empty trailing cells.
            for row in valueRange.get('values', []):
                a, b = (row + ['', ''])[:2]
                print('{0}, {1}'.format(a, b))


if __name__ == '__main__':
    main()
