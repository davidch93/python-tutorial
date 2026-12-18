# AGENTS.md

Small Python 3 examples in one package, `src/python_tutorial/`, with one subpackage per topic. The project is managed
with uv: dependencies live in `pyproject.toml` and `uv.lock`, test tools in the `dev` group. Run everything through
uv, never `pip`: `uv run python -m python_tutorial.<topic>.<script>`, `uv add <package>`, `uv sync`.

## Checks

```sh
./check
```
