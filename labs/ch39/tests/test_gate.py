"""The gate, and the check behind it, each in a small repository of its own."""

import shutil
import subprocess
from pathlib import Path

import at_the_gate
import pytest

LAB = Path(__file__).resolve().parent.parent
BASH = shutil.which("bash") or "bash"               # on Windows, there may be two of them. Take the one of this window


def git(folder, *words):
    names = ("-c", "user.name=Ada", "-c", "user.email=ada@example.com", "-c", "core.autocrlf=false")
    return subprocess.run(["git", "-C", str(folder), *names, *words], capture_output=True, encoding="utf-8")


@pytest.fixture
def desk(tmp_path):
    """A shared copy with the gate in it, and a desk with the finished project."""
    shared, desk = tmp_path / "shared.git", tmp_path / "desk"
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(shared))
    shutil.copytree(LAB / "firm", desk, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(LAB / "dated" / "commission.py", desk / "src")
    shutil.copy(LAB / "dated" / "rates.csv", desk / "data")
    for test in ("test_commission.py", "test_january_stays.py"):
        shutil.copy(LAB / "better" / test, desk / "tests")
    git(desk, "init", "-q", "-b", "main")
    git(desk, "remote", "add", "origin", str(shared))
    git(desk, "add", "--force", "data/rates.csv", ".")
    git(desk, "commit", "-q", "-m", "The project")
    shutil.copy(LAB / "check.sh", shared / "hooks")
    shutil.copy(LAB / "gate.sh", shared / "hooks" / "pre-receive")
    (shared / "hooks" / "pre-receive").chmod(0o755)
    return desk


def change(desk, file, old, new):
    text = (desk / file).read_text(encoding="utf-8")
    assert old in text
    (desk / file).write_text(text.replace(old, new), encoding="utf-8", newline="\n")
    git(desk, "commit", "-q", "-a", "-m", "A change")


def check(desk):
    return subprocess.run([BASH, str(LAB / "check.sh").replace("\\", "/")], cwd=desk, capture_output=True, encoding="utf-8")


def test_a_good_change_gets_in(desk):
    assert git(desk, "push", "-q", "origin", "main").returncode == 0


def test_a_bad_change_does_not_get_in_and_main_stays(desk):
    git(desk, "push", "-q", "origin", "main")
    before = git(desk, "rev-parse", "origin/main").stdout
    change(desk, "data/rates.csv", "a branch,1.00", "a branch,0.90")
    answer = git(desk, "push", "-q", "origin", "main")
    assert answer.returncode != 0 and "NO" in answer.stderr
    assert git(desk, "ls-remote", "origin", "main").stdout.split()[0] == before.strip()


def test_the_gate_lets_you_put_unfinished_work_on_a_branch(desk):
    change(desk, "data/rates.csv", "a branch,1.00", "a branch,0.90")
    assert git(desk, "push", "-q", "origin", "main:half-done").returncode == 0


def test_the_check_looks_at_the_commit_and_not_at_the_desk(desk):
    (desk / "src" / "month.py").write_text("this is no program\n", encoding="utf-8")
    assert check(desk).returncode == 0
    git(desk, "commit", "-q", "-a", "-m", "Now it is one")
    assert check(desk).returncode == 1


def test_a_file_that_was_forgotten_is_missed(desk):
    git(desk, "rm", "-q", "--cached", "data/rates.csv")
    git(desk, "commit", "-q", "-m", "It is still on my desk")
    answer = check(desk)
    assert (desk / "data" / "rates.csv").exists()
    assert answer.returncode == 1 and "No such file or directory: 'data/rates.csv'" in answer.stdout


def test_quick_questions_come_first(desk):
    change(desk, "src/month.py", "    totals: dict", "    today = date.today()\n    totals: dict")
    lines = check(desk).stdout.splitlines()
    assert lines[0].startswith("NO") and "Ruff" in lines[0]
    assert not any("pytest" in line for line in lines)


def test_four_of_the_five_are_refused_each_by_its_own_station(desk, monkeypatch, capsys):
    git(desk, "push", "-q", "origin", "main")
    monkeypatch.setattr(at_the_gate, "SHARED", desk.parent / "shared.git")
    at_the_gate.main()
    lines = capsys.readouterr().out.splitlines()
    assert [line.split()[0] for line in lines] == ["refused"] * 4 + ["let"]
    assert [line.split()[-1] for line in lines[:4]] == ["(pytest)", "(Ruff)", "(mypy)", "(pytest)"]
