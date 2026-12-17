import importlib.util
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(folder, name):
    """Load a script by path. The folders are not packages and `csv` must never go on sys.path."""
    path = ROOT / folder / f'{name}.py'
    module_name = f'{folder.replace("-", "_")}_{name}'
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module  # process pools pickle functions by module name
    spec.loader.exec_module(module)
    return module
