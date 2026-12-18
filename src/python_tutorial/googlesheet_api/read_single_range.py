from python_tutorial.googlesheet_api import googlesheet_credentials


def main():
    """Shows basic usage of the Sheets API.
    Creates a Sheets API service object and prints the names and majors of
    students in a sample spreadsheet:
    https://docs.google.com/spreadsheets/d/${spreadsheet_id}/edit
    """
    service = googlesheet_credentials.build_service()

    spreadsheet_id = '1wUkMMADvniH31gFWHYVCr397ZkZobvyxd1pXbksIe1s'
    range_name = 'Sheet1!A4:E14'
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id, range=range_name).execute()
    values = result.get('values')

    if not values:
        print('No data found.')
    else:
        for row in values:
            # Print columns A, B, C
            print('{0}, {1}, {2}'.format(row[0], row[1], row[2]))


if __name__ == '__main__':
    main()
