from helpers import load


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
    module = load('db-api', 'trino-connection')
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
