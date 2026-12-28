"""What Chapter 27 says about keeping changes, checked."""

import book as storage
import pytest
from book import Book, line_for
from changes import changes
from cut import cut_everywhere
from duck_diary import rows_after
from pages import Pages
from sorted_books import SortedBooks


@pytest.fixture
def few():
    """100 changes of 20 clients."""
    return [(f"{int(client_no) % 20:07}", balance) for client_no, balance in changes(100)]


def test_a_book_that_is_cut_anywhere_never_says_anything_wrong(few):
    cuts, wrong = cut_everywhere(few[:6])
    assert cuts > 150 and wrong == 0


def test_what_is_saved_after_an_accident_is_not_lost(tmp_path):
    path = tmp_path / "a.book"
    path.write_bytes(line_for("a", "1.00") + line_for("a", "2.00")[:-3])
    book = Book(path)
    book.put(("b", "3.00"))
    book.close()
    again = Book(path)
    assert (again.get("a"), again.get("b")) == ("1.00", "3.00")
    again.close()


def test_tidying_changes_no_balance_and_the_light_may_go(tmp_path, few, monkeypatch):
    book = Book(tmp_path / "a.book")
    book.put(*few)
    monkeypatch.setattr(storage.os, "replace", lambda *_: 1 / 0)     # the light goes before the new name
    with pytest.raises(ZeroDivisionError):
        book.tidy()
    monkeypatch.undo()
    book = Book(tmp_path / "a.book")
    assert {key: book.get(key) for key in book.tabs} == dict(few)
    book.tidy()
    assert {key: book.get(key) for key in book.tabs} == dict(few)
    assert book.path.stat().st_size == sum(len(line_for(*line)) for line in dict(few).items())
    book.close()


def test_sorted_books_agree_with_the_changes(tmp_path):
    store = SortedBooks(tmp_path, holds=50)
    many = changes(1_000)
    for change in many:
        store.put(*change)
    assert all(store.get(key)[0] == value for key, value in dict(many).items())
    store.merge()
    assert all(store.get(key)[0] == value for key, value in dict(many).items())
    assert store.get("9999999")[0] is None


@pytest.mark.parametrize("cut", [0, 1, 700, 2_000, 4_095])
def test_the_diary_repairs_a_page_that_is_half_written(tmp_path, cut):
    pages = Pages(tmp_path / "a.pages")
    pages.put(*[(f"{number:07}", "1.00") for number in range(100)])
    pages.checkpoint()
    pages.put(("0000000", "1000000.00"), ("0000099", "2.00"))
    pages.checkpoint(light_goes_after=cut)
    after = Pages(tmp_path / "a.pages")
    after.recover()
    assert [after.get(f"{number:07}") for number in range(100)] == ["1000000.00"] + ["1.00"] * 98 + ["2.00"]


def test_duckdb_keeps_whole_commits_only(shop):
    diary, ends = shop
    for number in (1, 3):
        assert rows_after(diary[:ends[number]]) == list(range(1, number + 1))
        assert rows_after(diary[:ends[number] - 1]) == list(range(1, number))
