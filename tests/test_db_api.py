import getpass
import importlib

from python_tutorial.db_api import trino_connection


class FakeCursor:
    def __init__(self):
        self.queries = []
        self.closed = False

    def execute(self, query):
        self.queries.append(query)

    def fetchall(self):
        return [('orders', 1), ('customer', 2)]

    def close(self):
        self.closed = True


def test_lists_tables_without_a_server(monkeypatch, capsys):
    module = importlib.reload(trino_connection)
    cursor = FakeCursor()
    seen = {}

    def fake_connect(**kwargs):
        seen.update(kwargs)
        return type('Conn', (), {'cursor': lambda self: cursor})()

    monkeypatch.setattr(module.dbapi, 'connect', fake_connect)
    module.main()
    assert capsys.readouterr().out.splitlines() == ['orders', 'customer']
    assert cursor.queries == ['show tables']
    assert cursor.closed
    assert (seen['host'], seen['port']) == ('localhost', 8080)
    assert (seen['catalog'], seen['schema']) == ('hive', 'default')
    assert seen['user'] == getpass.getuser()


def test_catalog_and_schema_can_be_overridden(monkeypatch):
    monkeypatch.setenv('TRINO_CATALOG', 'tpch')
    monkeypatch.setenv('TRINO_SCHEMA', 'tiny')
    config = importlib.reload(trino_connection).configTrino
    assert (config['catalog'], config['schema']) == ('tpch', 'tiny')
