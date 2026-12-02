"""make_engine creates the folder of the database it was given, and nothing else (in a container the app folder is read-only)."""
from pathlib import Path

import pytest

from app.database import make_engine


@pytest.fixture
def made(monkeypatch):
    calls: list[Path] = []
    real = Path.mkdir

    def record(self, *a, **k):
        calls.append(self)
        real(self, *a, **k)

    monkeypatch.setattr(Path, "mkdir", record)
    return calls


def test_it_creates_the_folder_of_the_database_file(tmp_path, made):
    target = tmp_path / "deep" / "er" / "hub.db"
    engine = make_engine(f"sqlite:///{target.as_posix()}")
    with engine.connect():
        pass
    engine.dispose()
    assert target.exists()
    assert set(made) <= {target.parent, target.parent.parent}  # never some other folder, such as the app's own data folder


@pytest.mark.parametrize("url", ["sqlite://", "sqlite:///:memory:"])
def test_an_in_memory_database_creates_no_folder(url, made):
    make_engine(url).dispose()
    assert made == []
