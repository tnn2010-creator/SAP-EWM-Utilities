import streamlit as st

# Nhúng các module chức năng
from modules.barcode_tool import render_barcode_page
from modules.bin_tool import render_bin_page

# --- 1. Cấu hình trang web ---
st.set_page_config(page_title="EWM Consultant Toolkit", page_icon="⚙️", layout="wide")

# ==========================================
# KHU VỰC SIDEBAR (THANH BÊN TRÁI)
# ==========================================
st.sidebar.title("🌐 Language / Ngôn ngữ")
languages = ["Tiếng Việt", "English", "Deutsch", "Français", "Español", "日本語"]
selected_lang = st.sidebar.selectbox("Select your language:", options=languages)

st.sidebar.markdown("---")

# --- Từ điển đa ngôn ngữ cho mục About ---
about_translations = {
    "Tiếng Việt": {
        "header": "ℹ️ Về Ứng Dụng",
        "content": "**SAP EWM Utilities Toolkit**\n\nỨng dụng này được phát triển nhằm cung cấp các tiện ích linh hoạt giúp tối ưu hóa quá trình thiết lập dữ liệu nền (Master Data) và vận hành kho trong hệ thống SAP EWM.\n\nMọi ý kiến đóng góp, xin vui lòng liên hệ:\n* 👨‍💻 **Phát triển bởi:** [Ngan Nguyen]\n* 📧 **Email:** [tnn2010@gmail.com]\n* 🔗 **LinkedIn:** [https://www.linkedin.com/in/ngannguyenthe/]"
    },
    "English": {
        "header": "ℹ️ About",
        "content": "**SAP EWM Utilities Toolkit**\n\nThis application aims to provide flexible utilities to optimize master data setup and warehouse operations within SAP EWM.\n\nFor feedback, please contact:\n* 👨‍💻 **Developer:** [Ngan Nguyen]\n* 📧 **Email:** [tnn2010@gmail.com]\n* 🔗 **LinkedIn:** [https://www.linkedin.com/in/ngannguyenthe/]"
    },
    "Deutsch": {
        "header": "ℹ️ Über die App",
        "content": "**SAP EWM Utilities Toolkit**\n\nEntwickelt zur Optimierung der Stammdateneinrichtung in SAP EWM.\n\nKontakt:\n* 👨‍💻 **Entwickler:** [Ngan Nguyen]\n* 📧 **E-Mail:** [tnn2010@gmail.com] 🔗 **LinkedIn:** [https://www.linkedin.com/in/ngannguyenthe/]"
    },
    "Français": {
        "header": "ℹ️ À propos",
        "content": "**Boîte à outils SAP EWM**\n\nDéveloppé pour optimiser la configuration des données de base dans SAP EWM.\n\nContact :\n* 👨‍💻 **Développeur :** [Ngan Nguyen]\n* 📧 **Email :** [tnn2010@gmail.com] 🔗 **LinkedIn:** [https://www.linkedin.com/in/ngannguyenthe/]"
    },
    "Español": {
        "header": "ℹ️ Acerca de",
        "content": "**Herramientas SAP EWM**\n\nDesarrollado para optimizar la configuración de datos maestros en SAP EWM.\n\nContacto:\n* 👨‍💻 **Desarrollador:** [Ngan Nguyen]\n* 📧 **Correo:** [tnn2010@gmail.com] 🔗 **LinkedIn:** [https://www.linkedin.com/in/ngannguyenthe/]"
    },
    "日本語": {
        "header": "ℹ️ アプリについて",
        "content": "**SAP EWM ツールキット**\n\nSAP EWMのマスターデータ設定を最適化するために開発されました。\n\n連絡先:\n* 👨‍💻 **開発者:** [Ngan Nguyen]\n* 📧 **メール:** [tnn2010@gmail.com] 🔗 **LinkedIn:** [https://www.linkedin.com/in/ngannguyenthe/]"
    }
}

t_about = about_translations[selected_lang]

# --- Hiển thị mục About trên Sidebar ---
st.sidebar.subheader(t_about["header"])
st.sidebar.info(t_about["content"])


# ==========================================
# KHU VỰC NỘI DUNG CHÍNH (MAIN CONTENT)
# ==========================================
# Từ điển cho tiêu đề và menu chính
app_translations = {
    "Tiếng Việt": {"title": "⚙️ Bộ Công Cụ Hỗ Trợ SAP EWM", "tabs": ["🏷️ Tạo Barcode", "🗄️ Tạo Danh sách Bin", "🚜 Product Master", "📦 Pack Spec"]},
    "English": {"title": "⚙️ SAP EWM Consultant Toolkit", "tabs": ["🏷️ Barcode Generator", "🗄️ Mass Bin Creation", "🚜 Product Master", "📦 Pack Spec"]},
    "Deutsch": {"title": "⚙️ SAP EWM Berater-Toolkit", "tabs": ["🏷️ Barcode-Generator", "🗄️ Massen-Bin-Erstellung", "🚜 Produktstamm", "📦 Packvorschrift"]},
    "Français": {"title": "⚙️ Boîte à outils SAP EWM", "tabs": ["🏷️ Générateur Code-barres", "🗄️ Création Bacs en Masse", "🚜 productos", "📦 Spéc. d'emballage"]},
    "Español": {"title": "⚙️ Herramientas SAP EWM", "tabs": ["🏷️ Generador Código Barras", "🗄️ Creación Masiva Ubicaciones", "🚜 Recurso", "📦 Especif. Embalaje"]},
    "日本語": {"title": "⚙️ SAP EWM コンサルタントツールキット", "tabs": ["🏷️ バーコード生成", "🗄️ 一括棚番作成", "🚜 製品データ", "📦 梱包仕様"]}
}

t_app = app_translations[selected_lang]

st.title(t_app["title"])
st.markdown("---")

# --- Tạo Menu Tabs ---
tab_barcode, tab_bin, tab_resource, tab_packspec = st.tabs(t_app["tabs"])

# --- Gọi hàm hiển thị vào từng Tab ---
with tab_barcode:
    render_barcode_page(selected_lang)

with tab_bin:
    render_bin_page(selected_lang)

with tab_resource:
    st.info("🚧 Module is under development...")

with tab_packspec:
    st.info("🚧 Module is under development...")