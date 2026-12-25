import streamlit as st
import barcode
from barcode.writer import ImageWriter
from io import BytesIO
from modules.label_pdf import LABEL_SIZES, MIN_MODULE_MM, build_label_pdf, module_width_mm

MAX_FIELD_CHARS = 18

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
            "err_field_len": "Lỗi: Trường \"{field}\" vượt quá tối đa {max} ký tự (hiện tại: {count})!",
            "err_logic": "Lỗi: Giá trị 'Từ' không được lớn hơn 'Đến'!",
            "err_aisle": "Lỗi: Số lượng Dãy không được quá 10 (Đang chọn: {count}).",
            "err_stack": "Lỗi: Số lượng Cột không được quá 10 (Đang chọn: {count}).",
            "err_level": "Lỗi: Số lượng Tầng không được quá 6 (Đang chọn: {count}).",
            "success": "Tạo thành công mã vạch cho", "download": "⬇️ Tải file PDF ({size})",
            "preview": "👁️ Xem trước nhãn", "preview_title": "Xem trước mã vạch",
            "preview_success": "Đang xem trước Storage Bin:",
            "warn_small_module": "Cảnh báo: Độ rộng vạch nhỏ nhất là {module:.3f} mm (< {min_mm:.2f} mm) trên khổ {size}; nhãn có thể không quét được bằng máy quét thông thường."
        },
        "English": {
            "title": "🏷️ Mass Barcode Label Generator", "desc": "Generate mass location labels (Code128) for SAP EWM (< 18 chars).",
            "size": "Label Size", "st_type": "Storage Type (e.g., FL01,RK01)",
            "aisle_pre": "Aisle Prefix", "aisle_from": "Aisle From", "aisle_to": "Aisle To",
            "stack_from": "Stack From", "stack_to": "Stack To", "use_level": "Enable Level (Uncheck for floor storage)",
            "level_from": "Level From", "level_to": "Level To", "btn": "Generate Mass PDF Labels", 
            "err_len": "Error: Storage Bin length exceeds 18 SAP EWM characters:",
            "err_field_len": "Error: Field \"{field}\" exceeds the maximum of {max} characters (current: {count})!",
            "err_logic": "Error: 'From' value cannot be greater than 'To'!",
            "err_aisle": "Error: Aisles cannot exceed 10 (Current: {count}).",
            "err_stack": "Error: Stacks cannot exceed 10 (Current: {count}).",
            "err_level": "Error: Levels cannot exceed 6 (Current: {count}).",
            "success": "Successfully generated barcodes for", "download": "⬇️ Download PDF ({size})",
            "preview": "👁️ Preview Label", "preview_title": "Barcode preview",
            "preview_success": "Previewing the first storage bin:",
            "warn_small_module": "Warning: Narrowest bar width is {module:.3f} mm (< {min_mm:.2f} mm) on {size}; labels may not scan reliably."
        },
        "Deutsch": {
            "title": "🏷️ Massen-Barcode-Etikettengenerator", "desc": "Massen-Standortetiketten erstellen (< 18 Zeichen).",
            "size": "Etikettengröße", "st_type": "Lagertyp", "aisle_pre": "Gang-Präfix", "aisle_from": "Gang von", "aisle_to": "Gang bis",
            "stack_from": "Regal von", "stack_to": "Regal bis", "use_level": "Ebene aktivieren",
            "level_from": "Ebene von", "level_to": "Ebene bis", "btn": "Massen-PDF generieren", 
            "err_len": "Fehler: Lagerplatzlänge > 18 Zeichen:", "err_logic": "Fehler: 'Von' darf nicht größer als 'Bis' sein!",
            "err_field_len": "Fehler: Feld \"{field}\" überschreitet das Maximum von {max} Zeichen (aktuell: {count})!",
            "err_aisle": "Fehler: Max 10 Gänge (Aktuell: {count}).", "err_stack": "Fehler: Max 10 Regale (Aktuell: {count}).", "err_level": "Fehler: Max 6 Ebenen (Aktuell: {count}).",
            "success": "Erfolgreich generiert für", "download": "⬇️ PDF herunterladen ({size})",
            "preview": "👁️ Etikettvorschau", "preview_title": "Barcodevorschau",
            "preview_success": "Vorschau des ersten Lagerplatzes:",
            "warn_small_module": "Warnung: Schmalste Strichbreite ist {module:.3f} mm (< {min_mm:.2f} mm) auf {size}; Etiketten sind möglicherweise nicht lesbar."
        },
        "Français": {
            "title": "🏷️ Générateur d'étiquettes en masse", "desc": "Générer des étiquettes en masse (< 18 caractères).",
            "size": "Taille", "st_type": "Type de stockage", "aisle_pre": "Préfixe", "aisle_from": "Allée de", "aisle_to": "Allée à",
            "stack_from": "Pile de", "stack_to": "Pile à", "use_level": "Activer le niveau",
            "level_from": "Niveau de", "level_to": "Niveau à", "btn": "Générer PDF", 
            "err_len": "Erreur : Longueur > 18 caractères :", "err_logic": "Erreur : 'De' > 'À' !",
            "err_field_len": "Erreur : Le champ « {field} » dépasse le maximum de {max} caractères (actuel : {count}) !",
            "err_aisle": "Erreur : Max 10 allées (Actuel: {count}).", "err_stack": "Erreur : Max 10 piles (Actuel: {count}).", "err_level": "Erreur : Max 6 niveaux (Actuel: {count}).",
            "success": "Généré avec succès pour", "download": "⬇️ Télécharger PDF ({size})",
            "preview": "👁️ Aperçu de l'étiquette", "preview_title": "Aperçu du code-barres",
            "preview_success": "Aperçu du premier emplacement:",
            "warn_small_module": "Avertissement : La largeur de barre minimale est de {module:.3f} mm (< {min_mm:.2f} mm) sur {size} ; les étiquettes peuvent ne pas être scannables."
        },
        "Español": {
            "title": "🏷️ Generador Masivo de Etiquetas", "desc": "Generar etiquetas de ubicación en masa (< 18 caracteres).",
            "size": "Tamaño", "st_type": "Tipo almacén", "aisle_pre": "Prefijo", "aisle_from": "Pasillo de", "aisle_to": "Pasillo a",
            "stack_from": "Pila de", "stack_to": "Pila a", "use_level": "Activar Nivel",
            "level_from": "Nivel de", "level_to": "Nivel a", "btn": "Generar PDF", 
            "err_len": "Error: Longitud > 18 caracteres:", "err_logic": "Error: 'De' > 'A'!",
            "err_field_len": "Error: El campo \"{field}\" supera el máximo de {max} caracteres (actual: {count})!",
            "err_aisle": "Error: Máx 10 pasillos (Actual: {count}).", "err_stack": "Error: Máx 10 pilas (Actual: {count}).", "err_level": "Error: Máx 6 niveles (Actual: {count}).",
            "success": "Generado con éxito para", "download": "⬇️ Descargar PDF ({size})",
            "preview": "👁️ Vista previa", "preview_title": "Vista previa del código",
            "preview_success": "Previsualizando la primera ubicación:",
            "warn_small_module": "Advertencia: El ancho mínimo de barra es {module:.3f} mm (< {min_mm:.2f} mm) en {size}; es posible que las etiquetas no se escaneen."
        },
        "日本語": {
            "title": "🏷️ 一括バーコードラベルジェネレーター", "desc": "SAP EWM用の一括ロケーションラベルを生成します（18文字未満）。",
            "size": "サイズ", "st_type": "保管タイプ", "aisle_pre": "通路プレフィックス", "aisle_from": "開始通路", "aisle_to": "終了通路",
            "stack_from": "開始スタック", "stack_to": "終了スタック", "use_level": "レベルを有効にする",
            "level_from": "開始レベル", "level_to": "終了レベル", "btn": "PDFを生成", 
            "err_len": "エラー: 長さが18文字を超えています:", "err_logic": "エラー: 開始値が終了値より大きいです！",
            "err_field_len": "エラー: 項目「{field}」は最大 {max} 文字を超えています (現在: {count})。",
            "err_aisle": "エラー: 通路は最大10まで (現在: {count}).", "err_stack": "エラー: スタックは最大10まで (現在: {count}).", "err_level": "エラー: レベルは最大6まで (現在: {count}).",
            "success": "生成成功:", "download": "⬇️ PDFをダウンロード ({size})",
            "preview": "👁️ ラベルをプレビュー", "preview_title": "バーコードプレビュー",
            "preview_success": "最初の保管ビンをプレビュー:",
            "warn_small_module": "警告: {size} では最小バー幅が {module:.3f} mm (< {min_mm:.2f} mm) のため、ラベルが読み取れない場合があります。"
        }
    }

    t = translations[lang]

    st.header(t["title"])
    st.write(t["desc"])

    col_size, col_type = st.columns(2)
    with col_size:
        page_size = st.selectbox(
            t["size"],
            options=list(LABEL_SIZES),
            index=1,
        )
    with col_type:
        storage_type = st.text_input(t["st_type"], value="FL01", max_chars=MAX_FIELD_CHARS)

    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("Aisle")
        aisle_prefix = st.text_input(t["aisle_pre"], value="A", max_chars=MAX_FIELD_CHARS)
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
        for name, value in ((t["st_type"], storage_type), (t["aisle_pre"], aisle_prefix)):
            if len(value) > MAX_FIELD_CHARS:
                st.error(t["err_field_len"].format(field=name, max=MAX_FIELD_CHARS, count=len(value)))
                return None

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

        invalid_bins = [b for b in bin_list if len(b) > MAX_FIELD_CHARS]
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
                min_module = min(module_width_mm(b, page_size) for b in bin_list)
                if min_module < MIN_MODULE_MM:
                    st.warning(
                        t["warn_small_module"].format(
                            module=min_module, min_mm=MIN_MODULE_MM, size=page_size
                        )
                    )

                progress_bar = st.progress(0)
                pdf_bytes = build_label_pdf(bin_list, page_size, progress_bar.progress)
                pdf_filename = f"Mass_Labels_{storage_type}_{page_size}.pdf"

                st.success(f"{t['success']} **{len(bin_list)}** bins!")
                st.download_button(
                    label=t["download"].format(size=page_size),
                    data=pdf_bytes,
                    file_name=pdf_filename,
                    mime="application/pdf"
                )
            except Exception as e:
                st.error(f"Error: {e}")
