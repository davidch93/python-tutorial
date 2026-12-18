import importlib
import inspect
import time

import pytest


DELAY = 0.05


def load(name):
    return importlib.import_module(f'python_tutorial.concurrent_future.{name}')


@pytest.mark.parametrize('name', ['threadpoolexecutor_example', 'processpoolexecutor_example'])
def test_pool_example_prints_and_returns(name, capsys):
    module = load(name)
    start = time.monotonic()
    result = module.main(DELAY, wait=DELAY * 6)
    assert time.monotonic() - start < 5
    assert result == 'hello'
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == 'False'
    assert lines[1] == 'True'
    assert lines[2].endswith('hello')


def test_default_delays_are_unchanged():
    for name in ['threadpoolexecutor_example', 'processpoolexecutor_example']:
        assert inspect.signature(load(name).main).parameters['delay'].default == 5
    params = inspect.signature(load('cleanup_threadpoolexecutor_example').main).parameters
    assert (params['delay1'].default, params['delay2'].default) == (3, 6)


def test_cleanup_example(capsys):
    module = load('cleanup_threadpoolexecutor_example')
    assert module.main(0.01, 0.02) == ('Hello', 'World')
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith('Start time: ')
    assert lines[1] == 'Hello World'
    assert lines[2].startswith('End time: ')
