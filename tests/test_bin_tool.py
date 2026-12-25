import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from modules import bin_tool
from modules.bin_tool import MAX_BINS, MAX_FIELD_CHARS, count_bins


@pytest.mark.parametrize(
    "aisle_start,aisle_end,stack_count,level_count,expected",
    [
        (1, 3, 10, 5, 150),
        (1, 100000, 10, 5, 5_000_000),
        (5, 2, 10, 5, 0),
        (1, 1000, 10, 5, 50_000),
    ],
)
def test_count_bins(aisle_start, aisle_end, stack_count, level_count, expected):
    assert count_bins(aisle_start, aisle_end, stack_count, level_count) == expected


def test_max_bins_constant():
    assert MAX_BINS == 50_000


def test_max_field_chars_constant():
    assert MAX_FIELD_CHARS == 18


DEFAULT_FIELDS = ["Y011", "FAST", "E1", "A"]


def _run_render(monkeypatch, aisle_start, aisle_end, stack_count, level_count, lang="English", fields=None):
    fake_st = MagicMock()
    col1, col2, col3 = MagicMock(), MagicMock(), MagicMock()
    for c in (col1, col2, col3):
        c.__enter__.return_value = c
        c.__exit__.return_value = False
    fake_st.columns.return_value = (col1, col2, col3)
    fake_st.text_input.side_effect = fields or DEFAULT_FIELDS
    fake_st.number_input.side_effect = [aisle_start, aisle_end, stack_count, level_count]
    fake_st.button.return_value = True
    monkeypatch.setattr(bin_tool, "st", fake_st)
    bin_tool.render_bin_page(lang)
    return fake_st


def test_over_cap_shows_error_and_builds_nothing(monkeypatch):
    fake_st = _run_render(monkeypatch, 1, 100000, 10, 5)
    fake_st.error.assert_called_once()
    msg = fake_st.error.call_args[0][0]
    assert "5,000,000" in msg or "5000000" in msg
    assert "50,000" in msg or "50000" in msg
    fake_st.success.assert_not_called()
    fake_st.download_button.assert_not_called()
    fake_st.stop.assert_not_called()


def test_inverted_range_shows_error_and_no_success(monkeypatch):
    fake_st = _run_render(monkeypatch, 5, 2, 10, 5)
    fake_st.error.assert_called_once()
    fake_st.success.assert_not_called()
    fake_st.download_button.assert_not_called()
    fake_st.stop.assert_not_called()


def test_valid_range_builds_bins(monkeypatch):
    fake_st = _run_render(monkeypatch, 1, 3, 10, 5)
    fake_st.error.assert_not_called()
    fake_st.success.assert_called_once()
    assert "150" in fake_st.success.call_args[0][0]
    fake_st.download_button.assert_called_once()


@pytest.mark.parametrize(
    "lang", ["Tiếng Việt", "English", "Deutsch", "Français", "Español", "日本語"]
)
def test_all_languages_handle_errors(monkeypatch, lang):
    fake_st = _run_render(monkeypatch, 1, 100000, 10, 5, lang=lang)
    fake_st.error.assert_called_once()
    fake_st2 = _run_render(monkeypatch, 5, 2, 10, 5, lang=lang)
    fake_st2.error.assert_called_once()


@pytest.mark.parametrize("slot", [0, 1, 2, 3])
def test_overlong_field_rejected_before_building(monkeypatch, slot):
    fields = list(DEFAULT_FIELDS)
    fields[slot] = "X" * (MAX_FIELD_CHARS + 1)
    fake_st = _run_render(monkeypatch, 1, 3, 10, 5, fields=fields)
    fake_st.error.assert_called_once()
    fake_st.success.assert_not_called()
    fake_st.download_button.assert_not_called()
    fake_st.stop.assert_not_called()


@pytest.mark.parametrize("slot", [0, 1, 2, 3])
def test_18_char_fields_accepted(monkeypatch, slot):
    fields = list(DEFAULT_FIELDS)
    fields[slot] = "Y" * MAX_FIELD_CHARS
    fake_st = _run_render(monkeypatch, 1, 3, 10, 5, fields=fields)
    fake_st.error.assert_not_called()
    fake_st.success.assert_called_once()


def test_boundary_1000_aisles_succeeds(monkeypatch):
    fake_st = _run_render(monkeypatch, 1, 1000, 10, 5)
    fake_st.error.assert_not_called()
    fake_st.success.assert_called_once()
    assert "50000" in fake_st.success.call_args[0][0]


def test_boundary_1001_aisles_rejected(monkeypatch):
    fake_st = _run_render(monkeypatch, 1, 1001, 10, 5)
    fake_st.error.assert_called_once()
    fake_st.success.assert_not_called()


def test_exact_50001_bins_rejected(monkeypatch):
    fake_st = _run_render(monkeypatch, 1, 3, 16667, 1)
    fake_st.error.assert_called_once()
    msg = fake_st.error.call_args[0][0]
    assert "50,001" in msg or "50001" in msg
    fake_st.success.assert_not_called()
    fake_st.download_button.assert_not_called()


@pytest.mark.parametrize(
    "lang", ["Tiếng Việt", "English", "Deutsch", "Français", "Español", "日本語"]
)
def test_all_languages_report_field_too_long(monkeypatch, lang):
    fake_st = _run_render(
        monkeypatch, 1, 3, 10, 5, lang=lang, fields=["X" * 19, "FAST", "E1", "A"]
    )
    fake_st.error.assert_called_once()
    msg = fake_st.error.call_args[0][0]
    assert "19" in msg and "18" in msg
