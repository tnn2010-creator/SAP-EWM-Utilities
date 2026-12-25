import streamlit as st
import pandas as pd

MAX_BINS = 50000
MAX_FIELD_CHARS = 18


def count_bins(aisle_start, aisle_end, stack_count, level_count):
    if aisle_start > aisle_end or stack_count <= 0 or level_count <= 0:
        return 0
    return (aisle_end - aisle_start + 1) * stack_count * level_count


def render_bin_page(lang):
    # --- Từ điển Đa ngôn ngữ ---
    translations = {
        "Tiếng Việt": {
            "title": "Trình Tạo Hàng Loạt Storage Bin", "desc": "Sinh ra danh sách Bin dựa trên quy tắc tự động tăng, xuất ra file CSV để upload vào SAP EWM.",
            "st_type": "Storage Type", "st_sec": "Storage Section", "bin_type": "Bin Type",
            "aisle_pre": "Tiền tố Dãy", "aisle_start": "Dãy bắt đầu", "aisle_end": "Dãy kết thúc",
            "stack_cnt": "Số lượng Cột mỗi dãy", "level_cnt": "Số lượng Tầng mỗi cột",
            "btn": "Tạo Danh Sách Bin", "success": "Đã tạo thành công", "download": "⬇️ Tải file CSV (Upload SAP EWM)",
            "err_range": "Lỗi: Dãy bắt đầu ({start}) không được lớn hơn Dãy kết thúc ({end})!",
            "err_max_bins": "Lỗi: Số lượng Bin yêu cầu ({count:,}) vượt quá giới hạn tối đa ({limit:,}).",
            "err_field_len": "Lỗi: Trường \"{field}\" vượt quá tối đa {max} ký tự (hiện tại: {count})!"
        },
        "English": {
            "title": "Mass Storage Bin Creation", "desc": "Generate a list of Bins based on auto-increment rules, export as CSV for SAP EWM upload.",
            "st_type": "Storage Type", "st_sec": "Storage Section", "bin_type": "Bin Type",
            "aisle_pre": "Aisle Prefix", "aisle_start": "Start Aisle", "aisle_end": "End Aisle",
            "stack_cnt": "Stacks per Aisle", "level_cnt": "Levels per Stack",
            "btn": "Generate Bins", "success": "Successfully created", "download": "⬇️ Download CSV (SAP EWM Upload)",
            "err_range": "Error: Start Aisle ({start}) cannot be greater than End Aisle ({end})!",
            "err_max_bins": "Error: Requested bin count ({count:,}) exceeds maximum limit ({limit:,}).",
            "err_field_len": "Error: Field \"{field}\" exceeds the maximum of {max} characters (current: {count})!"
        },
        "Deutsch": {
            "title": "Massen-Lagerplatz-Erstellung", "desc": "Generieren Sie eine Liste von Plätzen, Export als CSV für den SAP EWM Upload.",
            "st_type": "Lagertyp", "st_sec": "Lagerbereich", "bin_type": "Platztyp",
            "aisle_pre": "Gang-Präfix", "aisle_start": "Startgang", "aisle_end": "Endgang",
            "stack_cnt": "Regale pro Gang", "level_cnt": "Ebenen pro Regal",
            "btn": "Plätze generieren", "success": "Erfolgreich erstellt:", "download": "⬇️ CSV herunterladen (SAP EWM)",
            "err_range": "Fehler: Startgang ({start}) darf nicht größer als Endgang ({end}) sein!",
            "err_max_bins": "Fehler: Angeforderte Platzanzahl ({count:,}) überschreitet das Maximum ({limit:,}).",
            "err_field_len": "Fehler: Feld \"{field}\" überschreitet das Maximum von {max} Zeichen (aktuell: {count})!"
        },
        "Français": {
            "title": "Création de Bacs en Masse", "desc": "Générez une liste de bacs, exportez au format CSV pour le chargement SAP EWM.",
            "st_type": "Type de stockage", "st_sec": "Section de stockage", "bin_type": "Type de bac",
            "aisle_pre": "Préfixe d'allée", "aisle_start": "Allée de début", "aisle_end": "Allée de fin",
            "stack_cnt": "Piles par allée", "level_cnt": "Niveaux par pile",
            "btn": "Générer les bacs", "success": "Créé avec succès :", "download": "⬇️ Télécharger CSV (SAP EWM)",
            "err_range": "Erreur : L'allée de début ({start}) ne peut pas être supérieure à l'allée de fin ({end}) !",
            "err_max_bins": "Erreur : Le nombre de bacs demandé ({count:,}) dépasse la limite maximale ({limit:,}).",
            "err_field_len": "Erreur : Le champ « {field} » dépasse le maximum de {max} caractères (actuel : {count}) !"
        },
        "Español": {
            "title": "Creación Masiva de Ubicaciones", "desc": "Genere una lista de ubicaciones, exporte a CSV para carga en SAP EWM.",
            "st_type": "Tipo de almacén", "st_sec": "Sección de alm.", "bin_type": "Tipo de ubic.",
            "aisle_pre": "Prefijo Pasillo", "aisle_start": "Pasillo Inicial", "aisle_end": "Pasillo Final",
            "stack_cnt": "Pilas por Pasillo", "level_cnt": "Niveles por Pila",
            "btn": "Generar Ubicaciones", "success": "Creado con éxito :", "download": "⬇️ Descargar CSV (Carga SAP EWM)",
            "err_range": "Error: El Pasillo Inicial ({start}) no puede ser mayor que el Pasillo Final ({end})!",
            "err_max_bins": "Error: La cantidad solicitada ({count:,}) supera el límite máximo ({limit:,}).",
            "err_field_len": "Error: El campo \"{field}\" supera el máximo de {max} caracteres (actual: {count})!"
        },
        "日本語": {
            "title": "一括棚番作成", "desc": "自動インクリメントルールに基づいて棚番リストを生成し、SAP EWMアップロード用のCSVとしてエクスポートします。",
            "st_type": "保管タイプ", "st_sec": "保管域セクション", "bin_type": "棚番タイプ",
            "aisle_pre": "通路プレフィックス", "aisle_start": "開始通路", "aisle_end": "終了通路",
            "stack_cnt": "通路あたりのスタック数", "level_cnt": "スタックあたりのレベル数",
            "btn": "棚番を生成", "success": "正常に作成されました:", "download": "⬇️ CSVをダウンロード (SAP EWM アップロード)",
            "err_range": "エラー: 開始通路 ({start}) は終了通路 ({end}) より大きくできません！",
            "err_max_bins": "エラー: 要求された棚番数 ({count:,}) が上限 ({limit:,}) を超えています。",
            "err_field_len": "エラー: 項目「{field}」は最大 {max} 文字を超えています (現在: {count})。"
        }
    }

    t = translations[lang]

    st.header(f"🗄️ {t['title']}")
    st.write(t["desc"])

    col1, col2, col3 = st.columns(3)
    
    with col1:
        storage_type = st.text_input(t["st_type"], value="Y011", key="bin_st", max_chars=MAX_FIELD_CHARS)
        storage_section = st.text_input(t["st_sec"], value="FAST", key="bin_sec", max_chars=MAX_FIELD_CHARS)
        bin_type = st.text_input(t["bin_type"], value="E1", key="bin_type", max_chars=MAX_FIELD_CHARS)
        
    with col2:
        # Đã thêm key bắt đầu bằng chữ 'bin_' để phân biệt với tab Barcode
        aisle_prefix = st.text_input(t["aisle_pre"], value="A", key="bin_aisle_pre", max_chars=MAX_FIELD_CHARS)
        aisle_start = st.number_input(t["aisle_start"], min_value=1, value=1, key="bin_aisle_start")
        aisle_end = st.number_input(t["aisle_end"], min_value=1, value=3, key="bin_aisle_end")

    with col3:
        # Đã thêm key
        stack_count = st.number_input(t["stack_cnt"], min_value=1, value=10, key="bin_stack_cnt")
        level_count = st.number_input(t["level_cnt"], min_value=1, value=5, key="bin_level_cnt")

    if st.button(t["btn"], type="primary", key="btn_generate_bins"):
        for field_label, value in (
            (t["st_type"], storage_type), (t["st_sec"], storage_section),
            (t["bin_type"], bin_type), (t["aisle_pre"], aisle_prefix),
        ):
            if len(value) > MAX_FIELD_CHARS:
                st.error(t["err_field_len"].format(field=field_label, max=MAX_FIELD_CHARS, count=len(value)))
                return

        if aisle_start > aisle_end:
            st.error(t["err_range"].format(start=aisle_start, end=aisle_end))
            return

        total_bins = count_bins(aisle_start, aisle_end, stack_count, level_count)
        if total_bins > MAX_BINS:
            st.error(t["err_max_bins"].format(count=total_bins, limit=MAX_BINS))
            return

        bin_data = []
        for a in range(aisle_start, aisle_end + 1):
            aisle_str = f"{aisle_prefix}{a:02d}"
            for s in range(1, stack_count + 1):
                stack_str = f"{s:02d}"
                for l in range(1, level_count + 1):
                    level_str = f"{l:02d}"
                    bin_name = f"{aisle_str}-{stack_str}-{level_str}"
                    bin_data.append({
                        "Storage Bin": bin_name, "Storage Type": storage_type,
                        "Storage Section": storage_section, "Bin Type": bin_type,
                        "Max. Weight": "", "Aisle": aisle_str, "Stack": stack_str, "Level": level_str
                    })
        
        df = pd.DataFrame(bin_data)
        st.success(f"{t['success']} {len(df)} Storage Bins!")
        st.dataframe(df, use_container_width=True)
        
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(label=t["download"], data=csv, file_name=f"Mass_Bins_{storage_type}.csv", mime="text/csv")