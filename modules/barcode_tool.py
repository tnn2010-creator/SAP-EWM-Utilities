import streamlit as st
import barcode
from barcode.writer import ImageWriter
from fpdf import FPDF
import os
from io import BytesIO

def build_bin_list(storage_type, aisle_prefix, aisle_from, aisle_to,
                   stack_from, stack_to, use_level, level_from, level_to):
    bin_list = []
    for a in range(aisle_from, aisle_to + 1):
        aisle_str = f"{aisle_prefix}{a:02d}"
        for s in range(stack_from, stack_to + 1):
            stack_str = f"{s:02d}"
            if use_level:
                for l in range(level_from, level_to + 1):
                    bin_list.append(f"{storage_type}-{aisle_str}-{stack_str}-{l}")
            else:
                bin_list.append(f"{storage_type}-{aisle_str}-{stack_str}")
    return bin_list

def render_barcode_page(lang):
    # --- Từ điển Đa ngôn ngữ ---
    translations = {
        "Tiếng Việt": {
            "title": "🏷️ Trình Tạo Nhãn Mã Vạch Hàng Loạt", "desc": "Tạo hàng loạt nhãn định danh vị trí (Code128) chuẩn SAP EWM (< 18 ký tự).",
            "size": "Kích thước Nhãn", "st_type": "Storage Type (VD: FL01,RK01)",
            "aisle_pre": "Tiền tố Dãy", "aisle_from": "Dãy từ", "aisle_to": "Dãy đến",
            "stack_from": "Cột từ", "stack_to": "Cột đến", "use_level": "Bật/Tắt Tầng (Bỏ chọn nếu là hàng trệt)",
            "level_from": "Tầng từ", "level_to": "Tầng đến", "btn": "Tạo Hàng Loạt Nhãn PDF", 
            "err_len": "Lỗi: Chiều dài Storage Bin vượt quá 18 ký tự SAP EWM:",
            "err_logic": "Lỗi: Giá trị 'Từ' không được lớn hơn 'Đến'!",
            "err_aisle": "Lỗi: Số lượng Dãy không được quá 10 (Đang chọn: {count}).",
            "err_stack": "Lỗi: Số lượng Cột không được quá 10 (Đang chọn: {count}).",
            "err_level": "Lỗi: Số lượng Tầng không được quá 6 (Đang chọn: {count}).",
            "success": "Tạo thành công mã vạch cho", "download": "⬇️ Tải file PDF ({size})",
            "preview": "👁️ Xem trước nhãn", "preview_title": "Xem trước mã vạch",
            "preview_success": "Đang xem trước Storage Bin:"
        },
        "English": {
            "title": "🏷️ Mass Barcode Label Generator", "desc": "Generate mass location labels (Code128) for SAP EWM (< 18 chars).",
            "size": "Label Size", "st_type": "Storage Type (e.g., FL01,RK01)",
            "aisle_pre": "Aisle Prefix", "aisle_from": "Aisle From", "aisle_to": "Aisle To",
            "stack_from": "Stack From", "stack_to": "Stack To", "use_level": "Enable Level (Uncheck for floor storage)",
            "level_from": "Level From", "level_to": "Level To", "btn": "Generate Mass PDF Labels", 
            "err_len": "Error: Storage Bin length exceeds 18 SAP EWM characters:",
            "err_logic": "Error: 'From' value cannot be greater than 'To'!",
            "err_aisle": "Error: Aisles cannot exceed 10 (Current: {count}).",
            "err_stack": "Error: Stacks cannot exceed 10 (Current: {count}).",
            "err_level": "Error: Levels cannot exceed 6 (Current: {count}).",
            "success": "Successfully generated barcodes for", "download": "⬇️ Download PDF ({size})",
            "preview": "👁️ Preview Label", "preview_title": "Barcode preview",
            "preview_success": "Previewing the first storage bin:"
        },
        "Deutsch": {
            "title": "🏷️ Massen-Barcode-Etikettengenerator", "desc": "Massen-Standortetiketten erstellen (< 18 Zeichen).",
            "size": "Etikettengröße", "st_type": "Lagertyp", "aisle_pre": "Gang-Präfix", "aisle_from": "Gang von", "aisle_to": "Gang bis",
            "stack_from": "Regal von", "stack_to": "Regal bis", "use_level": "Ebene aktivieren",
            "level_from": "Ebene von", "level_to": "Ebene bis", "btn": "Massen-PDF generieren", 
            "err_len": "Fehler: Lagerplatzlänge > 18 Zeichen:", "err_logic": "Fehler: 'Von' darf nicht größer als 'Bis' sein!",
            "err_aisle": "Fehler: Max 10 Gänge (Aktuell: {count}).", "err_stack": "Fehler: Max 10 Regale (Aktuell: {count}).", "err_level": "Fehler: Max 6 Ebenen (Aktuell: {count}).",
            "success": "Erfolgreich generiert für", "download": "⬇️ PDF herunterladen ({size})",
            "preview": "👁️ Etikettvorschau", "preview_title": "Barcodevorschau",
            "preview_success": "Vorschau des ersten Lagerplatzes:"
        },
        "Français": {
            "title": "🏷️ Générateur d'étiquettes en masse", "desc": "Générer des étiquettes en masse (< 18 caractères).",
            "size": "Taille", "st_type": "Type de stockage", "aisle_pre": "Préfixe", "aisle_from": "Allée de", "aisle_to": "Allée à",
            "stack_from": "Pile de", "stack_to": "Pile à", "use_level": "Activer le niveau",
            "level_from": "Niveau de", "level_to": "Niveau à", "btn": "Générer PDF", 
            "err_len": "Erreur : Longueur > 18 caractères :", "err_logic": "Erreur : 'De' > 'À' !",
            "err_aisle": "Erreur : Max 10 allées (Actuel: {count}).", "err_stack": "Erreur : Max 10 piles (Actuel: {count}).", "err_level": "Erreur : Max 6 niveaux (Actuel: {count}).",
            "success": "Généré avec succès pour", "download": "⬇️ Télécharger PDF ({size})",
            "preview": "👁️ Aperçu de l'étiquette", "preview_title": "Aperçu du code-barres",
            "preview_success": "Aperçu du premier emplacement:"
        },
        "Español": {
            "title": "🏷️ Generador Masivo de Etiquetas", "desc": "Generar etiquetas de ubicación en masa (< 18 caracteres).",
            "size": "Tamaño", "st_type": "Tipo almacén", "aisle_pre": "Prefijo", "aisle_from": "Pasillo de", "aisle_to": "Pasillo a",
            "stack_from": "Pila de", "stack_to": "Pila a", "use_level": "Activar Nivel",
            "level_from": "Nivel de", "level_to": "Nivel a", "btn": "Generar PDF", 
            "err_len": "Error: Longitud > 18 caracteres:", "err_logic": "Error: 'De' > 'A'!",
            "err_aisle": "Error: Máx 10 pasillos (Actual: {count}).", "err_stack": "Error: Máx 10 pilas (Actual: {count}).", "err_level": "Error: Máx 6 niveles (Actual: {count}).",
            "success": "Generado con éxito para", "download": "⬇️ Descargar PDF ({size})",
            "preview": "👁️ Vista previa", "preview_title": "Vista previa del código",
            "preview_success": "Previsualizando la primera ubicación:"
        },
        "日本語": {
            "title": "🏷️ 一括バーコードラベルジェネレーター", "desc": "SAP EWM用の一括ロケーションラベルを生成します（18文字未満）。",
            "size": "サイズ", "st_type": "保管タイプ", "aisle_pre": "通路プレフィックス", "aisle_from": "開始通路", "aisle_to": "終了通路",
            "stack_from": "開始スタック", "stack_to": "終了スタック", "use_level": "レベルを有効にする",
            "level_from": "開始レベル", "level_to": "終了レベル", "btn": "PDFを生成", 
            "err_len": "エラー: 長さが18文字を超えています:", "err_logic": "エラー: 開始値が終了値より大きいです！",
            "err_aisle": "エラー: 通路は最大10まで (現在: {count}).", "err_stack": "エラー: スタックは最大10まで (現在: {count}).", "err_level": "エラー: レベルは最大6まで (現在: {count}).",
            "success": "生成成功:", "download": "⬇️ PDFをダウンロード ({size})",
            "preview": "👁️ ラベルをプレビュー", "preview_title": "バーコードプレビュー",
            "preview_success": "最初の保管ビンをプレビュー:"
        }
    }

    t = translations[lang]

    st.header(t["title"])
    st.write(t["desc"])

    col_size, col_type = st.columns(2)
    with col_size:
        page_size = st.selectbox(
            t["size"],
            options=[
                "100 x 150 mm",
                "100 x 50 mm",
                "75 x 50 mm",
                "50 x 25 mm",
                "25 x 15 mm",
            ],
            index=1,
        )
    with col_type:
        storage_type = st.text_input(t["st_type"], value="FL01")

    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("Aisle")
        aisle_prefix = st.text_input(t["aisle_pre"], value="A")
        aisle_from = st.number_input(t["aisle_from"], min_value=1, value=1)
        aisle_to = st.number_input(t["aisle_to"], min_value=1, value=2)

    with col2:
        st.subheader("Stack")
        stack_from = st.number_input(t["stack_from"], min_value=1, value=1)
        stack_to = st.number_input(t["stack_to"], min_value=1, value=5)

    with col3:
        st.subheader("Level")
        use_level = st.checkbox(t["use_level"], value=True)
        if use_level:
            level_from = st.number_input(t["level_from"], min_value=1, value=1)
            level_to = st.number_input(t["level_to"], min_value=1, value=3)
        else:
            level_from = 1
            level_to = 1

    def get_valid_bin_list():
        num_aisles = aisle_to - aisle_from + 1
        num_stacks = stack_to - stack_from + 1
        num_levels = level_to - level_from + 1 if use_level else 1

        if num_aisles <= 0 or num_stacks <= 0 or (use_level and num_levels <= 0):
            st.error(t["err_logic"])
            return None

        if num_aisles > 10:
            st.error(t["err_aisle"].format(count=num_aisles))
            return None
        if num_stacks > 10:
            st.error(t["err_stack"].format(count=num_stacks))
            return None
        if use_level and num_levels > 6:
            st.error(t["err_level"].format(count=num_levels))
            return None

        bin_list = build_bin_list(
            storage_type, aisle_prefix, aisle_from, aisle_to,
            stack_from, stack_to, use_level, level_from, level_to
        )

        invalid_bins = [b for b in bin_list if len(b) > 18]
        if invalid_bins:
            st.error(f"{t['err_len']} {invalid_bins[0]} (Length: {len(invalid_bins[0])})")
            return None

        return bin_list

    preview_col, generate_col = st.columns(2)
    with preview_col:
        preview_clicked = st.button(t["preview"])
    with generate_col:
        generate_clicked = st.button(t["btn"], type="primary")

    if preview_clicked:
        bin_list = get_valid_bin_list()
        if bin_list is not None:
            try:
                preview_code = bin_list[0]
                Code128 = barcode.get_barcode_class("code128")
                generated_barcode = Code128(preview_code, writer=ImageWriter())
                preview_buffer = BytesIO()
                generated_barcode.write(preview_buffer)

                st.markdown("---")
                st.subheader(t["preview_title"])
                st.info(f"{t['preview_success']} **{preview_code}**")
                st.image(preview_buffer.getvalue(), use_container_width=True)
            except Exception as e:
                st.error(f"Error: {e}")

    if generate_clicked:
        bin_list = get_valid_bin_list()
        if bin_list is None:
            st.stop()

        with st.spinner('Processing barcodes...'):
            try:
                label_sizes = {
                    "100 x 150 mm": (100, 150),
                    "100 x 50 mm": (100, 50),
                    "75 x 50 mm": (75, 50),
                    "50 x 25 mm": (50, 25),
                    "25 x 15 mm": (25, 15),
                }
                label_width, label_height = label_sizes[page_size]
                pdf = FPDF(orientation='P', format=(label_width, label_height))
                
                img_width = max(label_width - 10, 10)
                
                Code128 = barcode.get_barcode_class('code128')
                temp_files = []

                progress_bar = st.progress(0)
                total_bins = len(bin_list)
                label_font_size = 8 if label_width <= 25 else (10 if label_width <= 50 else 16)

                for index, bin_code in enumerate(bin_list):
                    generated_barcode = Code128(bin_code, writer=ImageWriter())
                    temp_img_path = f"temp_{index}"
                    generated_barcode.save(temp_img_path)
                    temp_files.append(f"{temp_img_path}.png")
                    
                    pdf.add_page()
                    pdf.set_font("Arial", 'B', size=label_font_size)
                    
                    center_x = (pdf.w - img_width) / 2
                    
                    pdf.cell(pdf.w - 20, 10, txt="Storage Bin", ln=True, align='L')
                    pdf.ln(5)
                    pdf.image(f"{temp_img_path}.png", x=center_x, y=pdf.get_y(), w=img_width)
                    
                    progress_bar.progress((index + 1) / total_bins)

                pdf_filename = f"Mass_Labels_{storage_type}_{page_size}.pdf"
                pdf.output(pdf_filename)
                
                with open(pdf_filename, "rb") as pdf_file:
                    pdf_bytes = pdf_file.read()
                
                for tmp_file in temp_files:
                    os.remove(tmp_file)
                os.remove(pdf_filename)

                st.success(f"{t['success']} **{total_bins}** bins!")
                st.download_button(
                    label=t["download"].format(size=page_size),
                    data=pdf_bytes,
                    file_name=pdf_filename,
                    mime="application/pdf"
                )
            except Exception as e:
                st.error(f"Error: {e}")