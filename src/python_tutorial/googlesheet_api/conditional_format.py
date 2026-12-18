from python_tutorial.googlesheet_api import googlesheet_credentials


def main():
    """Shows basic usage of the Sheets API.
    Creates a Sheets API service object and prints the names and majors of
    students in a sample spreadsheet:
    https://docs.google.com/spreadsheets/d/${spreadsheet_id}/edit
    """
    service = googlesheet_credentials.build_service()

    spreadsheet_id = '13GwLnie990w-mkR4d8x0yeFvCa-o1Tp7Ro8gE4Ag-d0'
    my_range = {
        'sheetId': 0,
        'startRowIndex': 0,
        'endRowIndex': 3,
        'startColumnIndex': 0,
        'endColumnIndex': 2,
    }
    requests = [
        {
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [my_range],
                    'booleanRule': {
                        'condition': {
                            'type': 'CUSTOM_FORMULA',
                            'values': [{'userEnteredValue': '=GT($B1,0)'}]
                        },
                        'format': {
                            'textFormat': {'foregroundColor': {'red': 1}}
                        }
                    }
                },
                'index': 0
            }
        },
        {
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [my_range],
                    'booleanRule': {
                        'condition': {
                            'type': 'CUSTOM_FORMULA',
                            'values': [{'userEnteredValue': '=LTE($B1,0)'}]
                        }
                    }
                },
                'index': 0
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
