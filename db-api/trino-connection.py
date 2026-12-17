import os

from trino import dbapi

configTrino = {
    'host': 'localhost',
    'port': 8080,
    'user': 'trino'
}

# `show tables` needs a catalog and schema on Trino. They are only set when asked for.
for _env, _key in (('TRINO_CATALOG', 'catalog'), ('TRINO_SCHEMA', 'schema')):
    if os.environ.get(_env):
        configTrino[_key] = os.environ[_env]


def main():
    cursor = dbapi.connect(**configTrino).cursor()
    cursor.execute('show tables')
    for row in cursor.fetchall():
        print(row[0])
    cursor.close()


if __name__ == '__main__':
    main()
