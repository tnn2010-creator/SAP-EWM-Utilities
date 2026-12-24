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
