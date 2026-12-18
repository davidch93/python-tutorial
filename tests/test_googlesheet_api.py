"""Tests the request each Google Sheets script sends, with a fake HTTP layer under the real googleapiclient."""
import argparse
import importlib
import json
from urllib.parse import parse_qs, unquote, urlparse

import pytest
from googleapiclient import discovery
from googleapiclient.http import HttpMockSequence

from python_tutorial.googlesheet_api import common, googlesheet_credentials

SHEET = '1wUkMMADvniH31gFWHYVCr397ZkZobvyxd1pXbksIe1s'
URL = 'https://docs.google.com/spreadsheets/d/' + SHEET + '/edit#gid=0'
VALUES = [['A1', 'B1', 'C1'], ['A2', 'B2', 'C2'], ['A3', 'B3', 'C3']]


REAL_BUILD = discovery.build


class Fake:
    """Answers the requests in order and records them."""

    def __init__(self, responses):
        self.http = HttpMockSequence([({'status': '200'}, json.dumps(r)) for r in responses])

    @property
    def requests(self):
        out = []
        for uri, method, body, _ in self.http.request_sequence:
            url = urlparse(uri)
            out.append({'method': method, 'path': unquote(url.path), 'query': parse_qs(url.query),
                        'body': json.loads(body) if body else None})
        return out


def install(monkeypatch, responses):
    """Make every service the scripts build use the fake HTTP layer, offline (the discovery documents are bundled)."""
    fake = Fake(responses)
    def build(service, version, **kwargs):
        return REAL_BUILD(service, version, http=fake.http, static_discovery=True)

    def no_credentials(*args, **kwargs):
        raise AssertionError('must not sign in')

    monkeypatch.setattr(googlesheet_credentials, 'build_service', lambda: build('sheets', 'v4'))
    monkeypatch.setattr(googlesheet_credentials, 'get_credentials', no_credentials)
    monkeypatch.setattr(discovery, 'build', build)
    return fake


def run(name, monkeypatch, responses, *argv):
    fake = install(monkeypatch, responses)
    importlib.import_module('python_tutorial.googlesheet_api.' + name).main(list(argv))
    return fake.requests


def only(requests):
    assert len(requests) == 1
    return requests[0]


def values_path(range_name):
    return '/v4/spreadsheets/{0}/values/{1}'.format(SHEET, range_name)


@pytest.mark.parametrize('value', [SHEET, URL, 'https://docs.google.com/spreadsheets/u/1/d/' + SHEET + '/edit'])
def test_spreadsheet_is_an_id_or_a_url(value):
    assert common.spreadsheet_id(value) == SHEET


@pytest.mark.parametrize('value', ['', 'https://example.com/d/abc', 'not an id!'])
def test_spreadsheet_rejects_other_values(value):
    with pytest.raises(argparse.ArgumentTypeError):
        common.spreadsheet_id(value)


def test_append_value(monkeypatch, capsys):
    req = only(run('append_value', monkeypatch, [{'updates': {'updatedCells': 9}}], URL))
    assert req['method'] == 'POST'
    assert req['path'] == values_path('Sheet1!A47:C49') + ':append'
    assert req['query']['valueInputOption'] == ['USER_ENTERED']
    assert req['body'] == {'values': VALUES}
    assert capsys.readouterr().out == '9 cells updated.\n'


def test_append_value_range_argument(monkeypatch):
    req = only(run('append_value', monkeypatch, [{'updates': {'updatedCells': 9}}], SHEET, 'Other!A1:C3'))
    assert req['path'] == values_path('Other!A1:C3') + ':append'


def test_write_single_range(monkeypatch, capsys):
    req = only(run('write_single_range', monkeypatch, [{'updatedCells': 9}], SHEET))
    assert req['method'] == 'PUT'
    assert req['path'] == values_path('Sheet1!A47:C49')
    assert req['query']['valueInputOption'] == ['USER_ENTERED']
    assert req['body'] == {'values': VALUES}
    assert capsys.readouterr().out == '9 cells updated.\n'


def test_write_columns_dimension(monkeypatch):
    req = only(run('write_single_range_with_columns_dimension', monkeypatch, [{'updatedCells': 9}], SHEET))
    assert req['method'] == 'PUT'
    assert req['path'] == values_path('Sheet1!A47:C49')
    assert req['query']['valueInputOption'] == ['USER_ENTERED']
    assert req['body'] == {'majorDimension': 'COLUMNS',
                           'values': [['A1', 'A2', 'A3'], ['B1', 'B2', 'B3'], ['C1', 'C2', 'C3']]}


def test_write_with_formula(monkeypatch):
    req = only(run('write_with_formula', monkeypatch, [{'updatedCells': 12}], SHEET))
    assert req['path'] == values_path('Sheet1!A47:D49')
    assert req['query']['valueInputOption'] == ['USER_ENTERED']
    assert req['body'] == {'values': [['A1', 100, 400, '=ABS(B47-C47)'],
                                      ['A2', 200, 100, '=ABS(B48-C48)'],
                                      ['A3', 300, 500, '=ABS(B49-C49)']]}


@pytest.mark.parametrize('name, response', [
    ('write_single_range', {'updatedCells': 1}),
    ('write_single_range_with_columns_dimension', {'updatedCells': 1}),
    ('write_with_formula', {'updatedCells': 1}),
    ('read_single_range', {}),
])
def test_range_argument(name, response, monkeypatch):
    req = only(run(name, monkeypatch, [response], SHEET, 'Other!B2:D4'))
    assert req['path'] == values_path('Other!B2:D4')


def test_read_short_rows_and_empty_range(monkeypatch, capsys):
    run('read_single_range', monkeypatch, [{'values': [['a', 'b'], ['c']]}], SHEET)
    assert capsys.readouterr().out == 'a, b, \nc, , \n'
    run('read_multiple_ranges', monkeypatch, [{'valueRanges': [{}, {'values': [['x']]}]}], SHEET)
    assert capsys.readouterr().out == "-----Value Range: {}\n-----Value Range: {'values': [['x']]}\nx, \n"


def test_write_multiple_ranges(monkeypatch, capsys):
    req = only(run('write_multiple_ranges', monkeypatch, [{'totalUpdatedCells': 9}], SHEET))
    assert req['path'] == '/v4/spreadsheets/{0}/values:batchUpdate'.format(SHEET)
    assert req['body'] == {'valueInputOption': 'USER_ENTERED',
                           'data': [{'range': 'Sheet1!A47:C49', 'values': VALUES}]}
    assert capsys.readouterr().out == 'Total 9 cells updated.\n'


def test_write_multiple_ranges_arguments(monkeypatch):
    req = only(run('write_multiple_ranges', monkeypatch, [{'totalUpdatedCells': 18}], SHEET, 'S!A1:C3', 'S!E1:G3'))
    assert [d['range'] for d in req['body']['data']] == ['S!A1:C3', 'S!E1:G3']


def test_read_single_range(monkeypatch, capsys):
    req = only(run('read_single_range', monkeypatch, [{'values': [['a', 'b', 'c', 'd']]}], SHEET))
    assert req['method'] == 'GET'
    assert req['path'] == values_path('Sheet1!A4:E14')
    assert capsys.readouterr().out == 'a, b, c\n'


def test_read_single_range_without_data(monkeypatch, capsys):
    run('read_single_range', monkeypatch, [{}], SHEET)
    assert capsys.readouterr().out == 'No data found.\n'


def test_read_multiple_ranges(monkeypatch, capsys):
    response = {'valueRanges': [{'values': [['a', 'b']]}]}
    req = only(run('read_multiple_ranges', monkeypatch, [response], SHEET))
    assert req['path'] == '/v4/spreadsheets/{0}/values:batchGet'.format(SHEET)
    assert req['query']['ranges'] == ['Sheet1!A4:C18', 'Sheet1!A20:C45']
    assert capsys.readouterr().out == "-----Value Range: {'values': [['a', 'b']]}\na, b\n"


def test_read_multiple_ranges_arguments(monkeypatch):
    req = only(run('read_multiple_ranges', monkeypatch, [{}], SHEET, 'S!A1:B2', 'S!D1:E2', 'S!G1:H2'))
    assert req['query']['ranges'] == ['S!A1:B2', 'S!D1:E2', 'S!G1:H2']


def batch_update(name, monkeypatch, *argv):
    req = only(run(name, monkeypatch, [{'replies': [{}]}], SHEET, *argv))
    assert req['method'] == 'POST'
    assert req['path'] == '/v4/spreadsheets/{0}:batchUpdate'.format(SHEET)
    return req['body']['requests']


def test_conditional_format(monkeypatch, capsys):
    requests = batch_update('conditional_format', monkeypatch)
    cells = {'sheetId': 0, 'startRowIndex': 0, 'endRowIndex': 3, 'startColumnIndex': 0, 'endColumnIndex': 2}
    assert requests == [
        {'addConditionalFormatRule': {'rule': {'ranges': [cells], 'booleanRule': {
            'condition': {'type': 'CUSTOM_FORMULA', 'values': [{'userEnteredValue': '=GT($B1,0)'}]},
            'format': {'textFormat': {'foregroundColor': {'red': 1}}}}}, 'index': 0}},
        {'addConditionalFormatRule': {'rule': {'ranges': [cells], 'booleanRule': {
            'condition': {'type': 'CUSTOM_FORMULA', 'values': [{'userEnteredValue': '=LTE($B1,0)'}]}}},
            'index': 0}},
    ]
    assert capsys.readouterr().out == '1 cells updated.\n'


@pytest.mark.parametrize('name', ['conditional_format', 'edit_cell_borders'])
def test_sheet_id_argument(name, monkeypatch):
    (request,) = batch_update(name, monkeypatch, '5')[:1]
    assert json.dumps(request).count('"sheetId": 5') == 1


def test_date_format(monkeypatch):
    cells = {'sheetId': 7, 'startRowIndex': 1, 'endRowIndex': 10, 'startColumnIndex': 0, 'endColumnIndex': 4}
    assert batch_update('date_format', monkeypatch, '7') == [{'repeatCell': {
        'range': cells,
        'cell': {'userEnteredFormat': {'numberFormat': {'type': 'DATE', 'pattern': 'yyyy-mm-dd hh:mm:ss'}}},
        'fields': 'userEnteredFormat.numberFormat'}}]


def test_edit_cell_borders(monkeypatch):
    (request,) = batch_update('edit_cell_borders', monkeypatch)
    borders = request['updateBorders']
    assert borders['range'] == {'sheetId': 0, 'startRowIndex': 1, 'endRowIndex': 10,
                                'startColumnIndex': 0, 'endColumnIndex': 4}
    line = {'style': 'SOLID', 'width': 1, 'color': {'blue': 1.0}}
    for side in ('top', 'bottom', 'left', 'right', 'innerHorizontal', 'innerVertical'):
        assert borders[side] == line


def test_create_googlesheet(monkeypatch, capsys):
    create = importlib.import_module('python_tutorial.googlesheet_api.create_googlesheet_with_service_account')
    fake = install(monkeypatch, [{'spreadsheetId': 'new'}, {}, {}, {}, {'updatedCells': 9}])
    monkeypatch.setattr(create, 'get_credentials', lambda scopes: None)

    create.main(['My title', '--writer', 'w1@example.com', '--writer', 'w2@example.com', '--reader', 'r@example.com'])

    requests = fake.requests
    assert [r['path'] for r in requests] == [
        '/v4/spreadsheets', '/drive/v3/files/new/permissions', '/drive/v3/files/new/permissions',
        '/drive/v3/files/new/permissions', '/v4/spreadsheets/new/values/Sheet1!A1:C3']
    assert requests[0]['body'] == {'properties': {'title': 'My title'}}
    assert [r['body'] for r in requests[1:4]] == [
        {'role': 'writer', 'type': 'user', 'emailAddress': 'w1@example.com'},
        {'role': 'writer', 'type': 'user', 'emailAddress': 'w2@example.com'},
        {'role': 'reader', 'type': 'user', 'emailAddress': 'r@example.com'}]
    assert requests[4]['body'] == {'values': VALUES}
    assert capsys.readouterr().out == '9 cells updated.\n'


def test_create_googlesheet_shares_with_nobody_by_default(monkeypatch):
    create = importlib.import_module('python_tutorial.googlesheet_api.create_googlesheet_with_service_account')
    fake = install(monkeypatch, [{'spreadsheetId': 'new'}, {'updatedCells': 9}])
    monkeypatch.setattr(create, 'get_credentials', lambda scopes: None)

    create.main(['My title'])

    assert [r['path'] for r in fake.requests] == ['/v4/spreadsheets', '/v4/spreadsheets/new/values/Sheet1!A1:C3']


SCRIPTS = ['append_value', 'conditional_format', 'create_googlesheet_with_service_account', 'date_format',
           'edit_cell_borders', 'read_multiple_ranges', 'read_single_range', 'write_multiple_ranges',
           'write_single_range', 'write_single_range_with_columns_dimension', 'write_with_formula']


@pytest.mark.parametrize('name', SCRIPTS)
def test_missing_spreadsheet_exits_with_2_before_signing_in(name, monkeypatch, capsys):
    def sign_in(*args, **kwargs):
        raise AssertionError('must not sign in')

    monkeypatch.setattr(googlesheet_credentials, 'build_service', sign_in)
    monkeypatch.setattr(googlesheet_credentials, 'get_credentials', sign_in)
    module = importlib.import_module('python_tutorial.googlesheet_api.' + name)
    monkeypatch.setattr(module, 'get_credentials', sign_in, raising=False)

    with pytest.raises(SystemExit) as exit_info:
        module.main([])

    assert exit_info.value.code == 2
    assert 'required' in capsys.readouterr().err
