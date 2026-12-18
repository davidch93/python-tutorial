import pathlib
import shutil
import subprocess
import tarfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SECRETS = {'client_secret.json', 'key-file.json', 'token.json'}


def test_build_leaves_credentials_out(tmp_path):
    project = tmp_path / 'project'
    project.mkdir()
    for name in ('pyproject.toml', 'README.md', '.python-version'):
        shutil.copy(ROOT / name, project / name)
    shutil.copytree(ROOT / 'src', project / 'src', ignore=shutil.ignore_patterns('__pycache__'))
    # Fake credentials where the README says to put them, and in the package folder as a worst case.
    for folder in (project / 'credentials', project / 'src' / 'python_tutorial' / 'googlesheet_api'):
        folder.mkdir(exist_ok=True)
        for name in SECRETS:
            (folder / name).write_text('{"fake": true}')

    out = tmp_path / 'dist'
    subprocess.run(['uv', 'build', '--out-dir', str(out)], cwd=project, check=True, capture_output=True)

    names = []
    for wheel in out.glob('*.whl'):
        names += zipfile.ZipFile(wheel).namelist()
    for sdist in out.glob('*.tar.gz'):
        names += tarfile.open(sdist).getnames()
    assert any(n.endswith('googlesheet_credentials.py') for n in names)  # the build really ran
    assert [n for n in names if pathlib.PurePosixPath(n).name in SECRETS] == []
