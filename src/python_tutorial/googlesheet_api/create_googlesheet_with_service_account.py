import argparse

from google.oauth2 import service_account
from googleapiclient import discovery

from python_tutorial.googlesheet_api.googlesheet_credentials import CREDENTIALS_DIR

json_key_file_name = str(CREDENTIALS_DIR / 'key-file.json')


class API:
    def __init__(self, credentials):
        self._credentials = credentials

    def build(self, service, version):
        return discovery.build(service, version, credentials=self._credentials)

    def get_api_kwargs(self):
        return {'credentials': self._credentials}


class Spreadsheet(API):
    def __init__(self, info, **kwargs):
        self._info = info
        super().__init__(**kwargs)

    @property
    def id(self):
        return self._info['spreadsheetId']

    @property
    def permissions(self):
        permissions = self._get_permissions()
        anyone = None
        writers = []
        readers = []
        for permission in permissions:
            # 'user', 'anyone', 'group', 'domain'
            permission_type = permission['type']
            # 'owner', 'commenter', 'reader', 'writer'
            permission_role = permission['role']
            if permission_type == 'anyone':
                if permission_role in ['owner', 'writer']:
                    anyone = 'write'
                elif permission_role in ['reader']:
                    anyone = 'read'
                elif permission_role in ['commenter']:
                    anyone = 'comment'
            elif permission_type == 'user':
                permission = self._get_permission(permission['id'])
                if permission_role in ['owner', 'writer']:
                    lst = writers
                elif permission_role in ['reader', 'commenter']:
                    lst = readers
                else:
                    raise RuntimeError('Protocol role unknown!')
                lst.append(permission['emailAddress'])
        return {
            'anyone': anyone,
            'writers': writers,
            'readers': readers,
        }

    def set_permissions(self, anyone=None, writers=None, readers=None):
        assert anyone in [None, 'writer', 'write',
                          'reader', 'read', 'w', 'r'], 'not in ["r", "w"]'

        drive = self.build('drive', 'v3')
        if anyone:
            role = {
                'r': 'reader',
                'read': 'reader',
                'reader': 'reader',
                'w': 'writer',
                'write': 'writer',
                'writer': 'writer',
            }
            body = {
                'role': role[anyone],
                'type': 'anyone',
            }
            drive.permissions().create(fileId=self.id, body=body).execute()
        for email in writers or []:
            body = {
                'role': 'writer',
                'type': 'user',
                'emailAddress': email,
            }
            drive.permissions().create(fileId=self.id, body=body).execute()
        for email in readers or []:
            body = {
                'role': 'reader',
                'type': 'user',
                'emailAddress': email,
            }
            drive.permissions().create(fileId=self.id, body=body).execute()

    def _get_permissions(self):
        drive = self.build('drive', 'v3')
        r = drive.permissions().list(fileId=self.id).execute()
        permissions = r.get('permissions', [])
        return permissions

    def _get_permission(self, permission_id):
        drive = self.build('drive', 'v3')
        fields = 'allowFileDiscovery,displayName,domain,emailAddress,' \
                 'expirationTime,id,kind,photoLink,role,type'
        permission = drive.permissions().get(
            fileId=self.id, permissionId=permission_id, fields=fields)
        return permission.execute()

    def __str__(self):
        return "Sheet(%s)" % self.id


class SpreadsheetService(API):
    def create(self, title, anyone=None, writers=None, readers=None):
        assert anyone in [None, 'write', 'read', 'comment', 'w', 'r', 'c'], \
            'not in ["r", "w", "c"]'
        sheets = self.build('sheets', 'v4')
        body = {'properties': {'title': title}}
        result = sheets.spreadsheets().create(body=body).execute()
        spreadsheet = Spreadsheet(result, **self.get_api_kwargs())
        spreadsheet.set_permissions(anyone=anyone, writers=writers,
                                    readers=readers)
        return spreadsheet.id

    def write(self, spreadsheet_id, range_name, body):
        sheets = self.build('sheets', 'v4')
        result = sheets.spreadsheets().values().update(
            spreadsheetId=spreadsheet_id, range=range_name,
            valueInputOption='USER_ENTERED', body=body).execute()
        print('{0} cells updated.'.format(result.get('updatedCells')))


def get_credentials(scopes: list) -> service_account.Credentials:
    return service_account.Credentials.from_service_account_file(json_key_file_name, scopes=scopes)


def create_example(title, writers=None, readers=None):
    credentials = get_credentials([
        'https://www.googleapis.com/auth/drive',
        'https://www.googleapis.com/auth/spreadsheets'])
    api = SpreadsheetService(credentials=credentials)
    return api.create(title, writers=writers, readers=readers)


def write_data_example(spreadsheet_id):
    credentials = get_credentials([
        'https://www.googleapis.com/auth/drive',
        'https://www.googleapis.com/auth/spreadsheets'])
    api = SpreadsheetService(credentials=credentials)
    range_name = 'Sheet1!A1:C3'
    body = {
        'values': [
            ['A1', 'B1', 'C1'],
            ['A2', 'B2', 'C2'],
            ['A3', 'B3', 'C3']
        ]
    }
    api.write(spreadsheet_id, range_name, body)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description='Create a spreadsheet with a service account and write sample values to it.')
    parser.add_argument('title', help='title of the new spreadsheet')
    parser.add_argument('--writer', action='append', default=[], metavar='EMAIL',
                        help='share the sheet with this address as writer (can be repeated)')
    parser.add_argument('--reader', action='append', default=[], metavar='EMAIL',
                        help='share the sheet with this address as reader (can be repeated)')
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    spreadsheet_id = create_example(args.title, writers=args.writer, readers=args.reader)
    write_data_example(spreadsheet_id)


if __name__ == '__main__':
    main()
