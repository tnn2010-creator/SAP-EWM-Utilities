import io, os, sys
from pathlib import Path
import pytest, pymupdf, zxingcpp
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from modules.label_pdf import LABEL_SIZES, build_label_pdf

BINS = ["FL01-A01-01-1", "FL01-A01-01-2"]

def inside(page):
    boxes = [d["rect"] for d in page.get_drawings()]
    boxes += [pymupdf.Rect(w[:4]) for w in page.get_text("words")]
    return len(boxes) >= 3 and all(page.rect.contains(b) for b in boxes)

@pytest.mark.parametrize("size", list(LABEL_SIZES))
def test_everything_inside_page(size):
    doc = pymupdf.open(stream=build_label_pdf(BINS, size), filetype="pdf")
    assert len(doc) == len(BINS)
    w, h = LABEL_SIZES[size]
    for p in doc:
        assert abs(p.rect.width - w * 72 / 25.4) < 0.1 and abs(p.rect.height - h * 72 / 25.4) < 0.1
        assert inside(p)

@pytest.mark.parametrize("size", ["100 x 150 mm", "100 x 50 mm", "75 x 50 mm", "50 x 25 mm"])
def test_scannable_at_203dpi(size):
    doc = pymupdf.open(stream=build_label_pdf(["FL01-A01-01-1"], size), filetype="pdf")
    img = Image.open(io.BytesIO(doc[0].get_pixmap(dpi=203).tobytes("png")))
    assert [r.text for r in zxingcpp.read_barcodes(img)] == ["FL01-A01-01-1"]

def test_longest_bin_fits_smallest_label():
    doc = pymupdf.open(stream=build_label_pdf(["W" * 18], "25 x 15 mm"), filetype="pdf")
    assert inside(doc[0])

def test_no_files_left_in_cwd(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    build_label_pdf(BINS, "50 x 25 mm")
    assert os.listdir(tmp_path) == []

def test_module_widths():
    import barcode
    n = len(barcode.get_barcode_class("code128")("FL01-A01-01-1").build()[0]) + 20
    for size, (w, _) in LABEL_SIZES.items():
        print(size, "module mm", round(w / n, 3), "dots@203", round(w / n * 203 / 25.4, 2), "dots@300", round(w / n * 300 / 25.4, 2))
    doc = pymupdf.open(stream=build_label_pdf(["FL01-A01-01-1"], "25 x 15 mm"), filetype="pdf")
    img = Image.open(io.BytesIO(doc[0].get_pixmap(dpi=600).tobytes("png")))
    assert [r.text for r in zxingcpp.read_barcodes(img)] == ["FL01-A01-01-1"]


def test_module_width_mm_and_threshold():
    from modules.label_pdf import MIN_MODULE_MM, module_width_mm

    assert MIN_MODULE_MM == 0.25
    assert module_width_mm("FL01-A01-01-1", "25 x 15 mm") < MIN_MODULE_MM
    assert module_width_mm("FL01-A01-01-1", "100 x 50 mm") >= MIN_MODULE_MM


@pytest.mark.parametrize("size", list(LABEL_SIZES))
@pytest.mark.parametrize("code", ["FL01-A01-01-1", "W" * 18])
def test_quiet_zone_at_least_2mm_and_10_modules(size, code):
    from modules.label_pdf import QUIET_MODULES, module_width_mm

    doc = pymupdf.open(stream=build_label_pdf([code], size), filetype="pdf")
    page = doc[0]
    rects = [d["rect"] for d in page.get_drawings()]
    assert rects, "no bars drawn"
    pt_to_mm = 25.4 / 72
    left_mm = min(r.x0 for r in rects) * pt_to_mm
    right_mm = (page.rect.width - max(r.x1 for r in rects)) * pt_to_mm
    mod_mm = module_width_mm(code, size)
    min_required = max(2.0, QUIET_MODULES * mod_mm)
    assert left_mm >= min_required - 1e-2, f"{size} {code}: left={left_mm:.3f} < {min_required:.3f}"
    assert right_mm >= min_required - 1e-2, f"{size} {code}: right={right_mm:.3f} < {min_required:.3f}"


def test_barcode_ui_warns_on_small_label_and_still_generates(monkeypatch):
    from unittest.mock import MagicMock
    from modules import barcode_tool

    fake_st = MagicMock()
    cols = []
    for _ in range(7):
        c = MagicMock()
        c.__enter__.return_value = c
        c.__exit__.return_value = False
        cols.append(c)
    fake_st.columns.side_effect = [
        (cols[0], cols[1]),
        (cols[2], cols[3], cols[4]),
        (cols[5], cols[6]),
    ]
    fake_st.selectbox.return_value = "25 x 15 mm"
    fake_st.text_input.side_effect = ["FL01", "A"]
    fake_st.number_input.side_effect = [1, 1, 1, 1, 1, 1]
    fake_st.checkbox.return_value = True
    fake_st.button.side_effect = [False, True]
    fake_st.spinner.return_value.__enter__.return_value = None
    fake_st.spinner.return_value.__exit__.return_value = False
    monkeypatch.setattr(barcode_tool, "st", fake_st)

    barcode_tool.render_barcode_page("English")

    fake_st.warning.assert_called_once()
    fake_st.download_button.assert_called_once()
    fake_st.success.assert_called_once()


def test_barcode_ui_shows_error_on_invalid_character(monkeypatch):
    from unittest.mock import MagicMock
    from modules import barcode_tool

    fake_st = MagicMock()
    cols = []
    for _ in range(7):
        c = MagicMock()
        c.__enter__.return_value = c
        c.__exit__.return_value = False
        cols.append(c)
    fake_st.columns.side_effect = [
        (cols[0], cols[1]),
        (cols[2], cols[3], cols[4]),
        (cols[5], cols[6]),
    ]
    fake_st.selectbox.return_value = "100 x 50 mm"
    fake_st.text_input.side_effect = ["Đ1", "A"]
    fake_st.number_input.side_effect = [1, 1, 1, 1, 1, 1]
    fake_st.checkbox.return_value = True
    fake_st.button.side_effect = [False, True]
    fake_st.spinner.return_value.__enter__.return_value = None
    fake_st.spinner.return_value.__exit__.return_value = False
    monkeypatch.setattr(barcode_tool, "st", fake_st)

    barcode_tool.render_barcode_page("English")

    fake_st.error.assert_called_once()
    fake_st.download_button.assert_not_called()
