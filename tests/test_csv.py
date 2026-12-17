import subprocess
import sys

from helpers import ROOT, load


def test_write_uses_no_blank_rows(tmp_path):
    module = load('csv', 'simple_operation')
    path = tmp_path / 'out.csv'
    module.write(path, ',', '"', [[1, 'ok'], [2, 'yes']])
    assert path.read_bytes() == b'1,ok\r\n2,yes\r\n'


def test_read_prints_rows(tmp_path, capsys):
    module = load('csv', 'simple_operation')
    path = tmp_path / 'in.csv'
    module.write(path, ';', "'", [['a b', "it's"], [3, 'x']])
    module.read(path, ';', "'")
    assert capsys.readouterr().out == "a b, it's\n3, x\n"


def test_script_prints_and_leaves_no_file(tmp_path):
    out = subprocess.run([sys.executable, str(ROOT / 'csv' / 'simple_operation.py')],
                         cwd=tmp_path, capture_output=True, text=True, check=True).stdout
    assert out == '1, ok\n2, yes\n'
    assert list(tmp_path.iterdir()) == []
