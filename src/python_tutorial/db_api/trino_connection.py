import getpass
import os

from trino import dbapi

configTrino = {
    'host': 'localhost',
    'port': 8080,
    'user': getpass.getuser(),
    # PyHive connected to hive.default unless told otherwise. TRINO_CATALOG and TRINO_SCHEMA override them.
    'catalog': os.environ.get('TRINO_CATALOG') or 'hive',
    'schema': os.environ.get('TRINO_SCHEMA') or 'default'
}


def main():
    cursor = dbapi.connect(**configTrino).cursor()
    cursor.execute('show tables')
    for row in cursor.fetchall():
        print(row[0])
    cursor.close()


if __name__ == '__main__':
    main()
