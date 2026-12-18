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
            'updateBorders': {
                'range': my_range,
                'top': {
                    'style': 'SOLID',
                    'width': 1,
                    'color': {
                        'blue': 1.0
                    },
                },
                'bottom': {
                    'style': 'SOLID',
                    'width': 1,
                    'color': {
                        'blue': 1.0
                    },
                },
                'left': {
                    'style': 'SOLID',
                    'width': 1,
                    'color': {
                        'blue': 1.0
                    },
                },
                'right': {
                    'style': 'SOLID',
                    'width': 1,
                    'color': {
                        'blue': 1.0
                    },
                },
                'innerHorizontal': {
                    'style': 'SOLID',
                    'width': 1,
                    'color': {
                        'blue': 1.0
                    },
                },
                'innerVertical': {
                    'style': 'SOLID',
                    'width': 1,
                    'color': {
                        'blue': 1.0
                    },
                },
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
