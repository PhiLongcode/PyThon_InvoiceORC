import streamlit as st
import pandas as pd
from PIL import Image

from services.invoice_service import process_invoice
from database.sqlite_db import create_db
from database.sqlite_db import create_db

# -----------------------------
# App setup
# -----------------------------
st.set_page_config(
    page_title="Invoice OCR System",
    layout="wide"
)

create_db()

# -----------------------------
# UI Styling
# -----------------------------
st.markdown("""
<style>
.main { background-color: #f8fafc; }
h1 { color: #0f172a; }
.stButton>button {
    background-color: #2563eb;
    color: white;
    border-radius: 8px;
    padding: 0.5rem 1rem;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# Sidebar
# -----------------------------
with st.sidebar:
    st.markdown("## 📄 Invoice OCR")
    st.markdown("AI-powered invoice extraction")
    st.markdown("---")
    st.markdown("✔ Multi-language OCR")
    st.markdown("✔ Line items extraction")
    st.markdown("✔ Excel export")

# -----------------------------
# Main UI
# -----------------------------
st.title("📄 Invoice OCR & Data Extraction")
st.caption("Professional AI-powered document automation platform")

col1, col2 = st.columns([1, 2])

with col1:
    uploaded_file = st.file_uploader(
        "Upload Invoice (PDF / Image)",
        type=["png", "jpg", "jpeg", "pdf"]
    )

with col2:
    st.subheader("Preview")
    if uploaded_file and uploaded_file.type != "application/pdf":
        st.image(Image.open(uploaded_file), use_column_width=True)
    elif uploaded_file:
        st.write("📄 PDF uploaded")

# -----------------------------
# Processing Backend Cache
# -----------------------------
@st.cache_data(show_spinner=False)
def fetch_invoice_data(file_bytes, mime_type, file_name):
    return process_invoice(file_bytes, mime_type, file_name)

# -----------------------------
# Interaction
# -----------------------------
if uploaded_file:
    try:
        # Reset stream pointer just in case Streamlit or PIL read it earlier
        uploaded_file.seek(0)
        file_bytes = uploaded_file.read()
        
        # Google Document AI requires strict MIME types
        mime_type = uploaded_file.type
        if mime_type == "image/jpg":
            mime_type = "image/jpeg"
        elif not mime_type:
            # Fallback based on extension
            if uploaded_file.name.lower().endswith(".pdf"):
                mime_type = "application/pdf"
            elif uploaded_file.name.lower().endswith(".png"):
                mime_type = "image/png"
            else:
                mime_type = "image/jpeg"

        # Fetch the data via Google API (Cached so checking boxes doesn't re-run)
        with st.spinner("🤖 Đang nhờ AI phân tích hóa đơn..."):
            data = fetch_invoice_data(file_bytes, mime_type, uploaded_file.name)

        st.markdown("---")
        st.subheader("⚙️ Tùy Chỉnh Trường Dữ Liệu")

        # Dynamically discover all fields returned by the AI
        ignore_keys = {"invoice_type", "confidence_score", "line_items"}
        all_detected_keys = [k for k in data.keys() if k not in ignore_keys]

        # Use the right column for the multiselect to make UI nicer
        selected_keys = st.multiselect(
            "Chọn các cột muốn giữ lại trong báo cáo:",
            options=all_detected_keys + ["line_items"],
            default=all_detected_keys + (["line_items"] if data.get("line_items") else []),
            help="Bỏ chọn các trường dữ liệu AI quét thừa hoặc bạn không cần"
        )

        st.subheader("📊 Invoice Data")
        
        # Display Invoice Classification
        st.info(f"🏷️ **Phân loại tự động:** `{data.get('invoice_type', 'UNKNOWN')}`")
        
        # Display Confidence Score
        conf_score = data.get('confidence_score', 0.0)
        st.write(f"**Độ tin cậy (Confidence Score):** {int(conf_score * 100)}%")
        if conf_score >= 0.90:
            st.progress(conf_score, text="✨ Độ tin cậy cao")
        elif conf_score >= 0.50:
            st.progress(conf_score, text="⚠️ Yêu cầu đối chiếu lại")
        else:
            st.progress(conf_score, text="❌ Nhận diện mờ / Thiếu sót nhiều")
            
        # Build dynamic DataFrame for main fields based on selection
        main_fields_data = {}
        for key in selected_keys:
            if key != "line_items" and key in data:
                main_fields_data[key] = data.get(key)
                
        main_df = pd.DataFrame([main_fields_data]) if main_fields_data else pd.DataFrame()
        if not main_df.empty:
            st.dataframe(main_df, use_container_width=True)

        items_df = pd.DataFrame()
        if "line_items" in selected_keys and data.get("line_items"):
            st.subheader("📦 Line Items Component")
            # Flatten out properties from dictionaries 
            items_df = pd.DataFrame(data["line_items"])
            st.dataframe(items_df, use_container_width=True)

        # Export logic
        if not items_df.empty:
            if not main_df.empty:
                export_df = items_df.copy()
                for col in main_df.columns:
                    export_df[col] = main_df.iloc[0][col]
            else:
                export_df = items_df
        else:
            export_df = main_df
            
        if not export_df.empty:
            export_df.to_excel("invoice_data.xlsx", index=False)

        with open("invoice_data.xlsx", "rb") as f:
            st.download_button(
                "📥 Download Excel",
                f,
                file_name="invoice_data.xlsx"
            )

    except Exception as e:
        st.error("❌ Processing failed. Please try another invoice.")
        st.exception(e)
