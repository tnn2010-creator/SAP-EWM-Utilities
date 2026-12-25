"""Dựng PDF nhãn Storage Bin, bố cục co theo khổ tem."""
import barcode
from fpdf import FPDF

# (rộng, cao) tính bằng mm
LABEL_SIZES = {
    "100 x 150 mm": (100, 150),
    "100 x 50 mm": (100, 50),
    "75 x 50 mm": (75, 50),
    "50 x 25 mm": (50, 25),
    "25 x 15 mm": (25, 15),
}

TITLE = "Storage Bin"
MARGIN_RATIO = 0.06  # lề theo cạnh ngắn
TITLE_RATIO = 0.16  # dòng tiêu đề theo chiều cao tem
TITLE_MAX_MM = 10
TEXT_RATIO = 0.14  # dòng mã bin dưới vạch
TEXT_MAX_MM = 8
QUIET_MODULES = 10  # vùng trắng hai bên, chuẩn Code128
MIN_QUIET_MM = 2.0  # vùng trắng tối thiểu mỗi bên (mm)
MIN_MODULE_MM = 0.25  # độ rộng module tối thiểu để quét ổn định
MM_TO_PT = 72 / 25.4


def _module_width_for_bits(page_w, n_bits):
    return min(
        page_w / (n_bits + 2 * QUIET_MODULES),
        (page_w - 2 * MIN_QUIET_MM) / n_bits,
    )


def module_width_mm(code, page_size):
    """Trả về độ rộng một module (mm) cho mã bin và khổ tem."""
    bits = barcode.get_barcode_class("code128")(code).build()[0]
    page_w = LABEL_SIZES[page_size][0]
    return _module_width_for_bits(page_w, len(bits))


def _fit_text(pdf, text, max_w, max_h):
    """Cỡ chữ lớn nhất vừa cả chiều rộng lẫn chiều cao."""
    pdf.set_font("Helvetica", "B", size=max_h * MM_TO_PT * 0.7)
    width = pdf.get_string_width(text)
    if width > max_w * 0.95:
        pdf.set_font_size(pdf.font_size_pt * max_w * 0.95 / width)


def _draw_bars(pdf, code, y, height):
    """Vẽ vạch dạng vector: rộng hết khổ tem, sắc nét khi in."""
    bits = barcode.get_barcode_class("code128")(code).build()[0]
    n_bits = len(bits)
    module = _module_width_for_bits(pdf.w, n_bits)
    quiet_mm = (pdf.w - n_bits * module) / 2
    pdf.set_fill_color(0)
    start = 0
    for index in range(1, n_bits + 1):
        if index == n_bits or bits[index] != bits[start]:
            if bits[start] == "1":
                x = quiet_mm + start * module
                pdf.rect(x, y, (index - start) * module, height, style="F")
            start = index


def _add_label(pdf, code):
    pdf.add_page()
    margin = min(pdf.w, pdf.h) * MARGIN_RATIO
    inner_w = pdf.w - 2 * margin
    title_h = min(pdf.h * TITLE_RATIO, TITLE_MAX_MM)
    text_h = min(pdf.h * TEXT_RATIO, TEXT_MAX_MM)
    bar_y = margin + title_h
    bar_h = min(pdf.h - bar_y - text_h - margin, pdf.w * 0.5)

    _fit_text(pdf, TITLE, inner_w, title_h)
    pdf.set_xy(margin, margin)
    pdf.cell(inner_w, title_h, TITLE)
    _draw_bars(pdf, code, bar_y, bar_h)
    _fit_text(pdf, code, inner_w, text_h)
    pdf.set_xy(margin, bar_y + bar_h)
    pdf.cell(inner_w, text_h, code, align="C")


def build_label_pdf(bin_list, page_size, on_progress=None):
    """Trả về bytes của PDF, mỗi bin một trang."""
    pdf = FPDF(format=LABEL_SIZES[page_size])
    pdf.set_auto_page_break(False)
    for index, code in enumerate(bin_list, start=1):
        _add_label(pdf, code)
        if on_progress:
            on_progress(index / len(bin_list))
    return bytes(pdf.output())
