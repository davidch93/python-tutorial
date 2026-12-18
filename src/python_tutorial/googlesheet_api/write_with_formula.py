from python_tutorial.googlesheet_api import googlesheet_credentials


def main():
    """Shows basic usage of the Sheets API.
    Creates a Sheets API service object and prints the names and majors of
    students in a sample spreadsheet:
    https://docs.google.com/spreadsheets/d/${spreadsheet_id}/edit
    """
    service = googlesheet_credentials.build_service()

    spreadsheet_id = '1wUkMMADvniH31gFWHYVCr397ZkZobvyxd1pXbksIe1s'
    range_name = 'Sheet1!A47:D49'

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
