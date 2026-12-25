import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import modules.barcode_tool as barcode_tool
from modules.barcode_tool import MAX_FIELD_CHARS
from modules.label_pdf import LABEL_SIZES

LANGS = ["Tiếng Việt", "English", "Deutsch", "Français", "Español", "日本語"]


class _Stop(Exception):
    """Mirrors streamlit.st.stop() halting the script."""



def test_max_field_chars_constant():
    assert MAX_FIELD_CHARS == 18


def _run_barcode_render(
    monkeypatch, values=None, aisles=(1, 2), stacks=(1, 5), levels=(1, 3), lang="English"
):
    fake_st = MagicMock()
    fake_st.columns.side_effect = [
        (MagicMock(), MagicMock()),
        (MagicMock(), MagicMock(), MagicMock()),
        (MagicMock(), MagicMock()),
    ]
    fake_st.selectbox.return_value = list(LABEL_SIZES)[1]
    fake_st.text_input.side_effect = values or ["FL01", "A"]
    fake_st.number_input.side_effect = [aisles[0], aisles[1], stacks[0], stacks[1], levels[0], levels[1]]
    fake_st.checkbox.return_value = True
    fake_st.button.side_effect = [False, True]
    fake_st.stop.side_effect = _Stop()

    monkeypatch.setattr(barcode_tool, "st", fake_st)
    monkeypatch.setattr(barcode_tool, "module_width_mm", MagicMock(return_value=0.3))
    monkeypatch.setattr(barcode_tool, "build_label_pdf", MagicMock(return_value=b"%PDF-1.4 fake"))
    spy = MagicMock(wraps=barcode_tool.build_bin_list)
    monkeypatch.setattr(barcode_tool, "build_bin_list", spy)

    try:
        barcode_tool.render_barcode_page(lang)
    except _Stop:
        pass
    return fake_st, spy


@pytest.mark.parametrize("slot", [0, 1])
def test_overlong_label_input_rejected_before_build(monkeypatch, slot):
    values = ["FL01", "A"]
    values[slot] = "Z" * 1_000_000
    fake_st, spy = _run_barcode_render(monkeypatch, values=values)
    fake_st.error.assert_called_once()
    spy.assert_not_called()
    fake_st.download_button.assert_not_called()


@pytest.mark.parametrize("slot", [0, 1])
def test_18_char_label_inputs_reach_build(monkeypatch, slot):
    values = ["FL01", "A"]
    values[slot] = "W" * MAX_FIELD_CHARS
    fake_st, spy = _run_barcode_render(monkeypatch, values=values)
    assert spy.call_count == 1


@pytest.mark.parametrize("lang", LANGS)
def test_all_languages_report_overlong_label_field(monkeypatch, lang):
    fake_st, spy = _run_barcode_render(monkeypatch, values=["F" * 1000, "A"], lang=lang)
    fake_st.error.assert_called_once()
    spy.assert_not_called()
    msg = fake_st.error.call_args[0][0]
    assert "1000" in msg and "18" in msg


def test_overlong_bin_name_rejected_after_build(monkeypatch):
    fake_st, spy = _run_barcode_render(
        monkeypatch, values=["FL01Y01101", "ABCDEFGHIJ"], aisles=(1, 2), stacks=(1, 5), levels=(1, 3)
    )
    fake_st.error.assert_called_once()
    msg = fake_st.error.call_args[0][0]
    assert "exceeds 18 SAP EWM characters" in msg
    fake_st.download_button.assert_not_called()
    assert spy.call_count == 1
