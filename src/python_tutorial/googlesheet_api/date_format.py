from python_tutorial.googlesheet_api import common, googlesheet_credentials


def main(argv=None):
    """Shows basic usage of the Sheets API.
    Creates a Sheets API service object and prints the names and majors of
    students in a sample spreadsheet:
    https://docs.google.com/spreadsheets/d/${spreadsheet_id}/edit
    """
    args = common.parse_args(main.__doc__, argv, sheet_id=True)
    service = googlesheet_credentials.build_service()

    spreadsheet_id = args.spreadsheet
    my_range = {
        'sheetId': args.sheet_id,
        'startRowIndex': 1,
        'endRowIndex': 10,
        'startColumnIndex': 0,
        'endColumnIndex': 4,
    }
    requests = [
        {
            'repeatCell': {
                'range': my_range,
                'cell': {
                    'userEnteredFormat': {
                        'numberFormat': {
                            'type': 'DATE',
                            'pattern': 'yyyy-mm-dd hh:mm:ss'
                        }
                    }
                },
                'fields': 'userEnteredFormat.numberFormat'
            }
        }
    ]
    body = {
        'requests': requests
    }

    result = service.spreadsheets() \
        .batchUpdate(spreadsheetId=spreadsheet_id, body=body).execute()
    print('{0} cells updated.'.format(len(result.get('replies'))))


if __name__ == '__main__':
    main()
