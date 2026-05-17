import streamlit as st
import google.generativeai as genai
from PIL import Image
import datetime

# 1. KONFIGURASI KEAMANAN UNTUK AKSES PUBLIK
try:
    # Mengambil API Key dari Environment Secrets (Aman untuk Publik)
    API_KEY = st.secrets["GEMINI_API_KEY"]
    genai.configure(api_key=API_KEY)
except KeyError:
    st.error("Konfigurasi API Key tidak ditemukan! Pastikan Anda sudah mengaturnya di Advanced Settings Streamlit Cloud.")
    st.stop()

# Menggunakan model terbaru
target_model = "gemini-2.5-flash"
model = genai.GenerativeModel(model_name=target_model)

# 2. TAMPILAN DASHBOARD
st.set_page_config(page_title="XAU/USD Pro Analyst", layout="wide")
st.title("🛡️ XAU/USD Intelligence Fusion Analyst")
st.markdown("---")

# INITIALIZATION MEMORY SYSTEM
if "previous_analysis" not in st.session_state:
    st.session_state["previous_analysis"] = None

# 3. SIDEBAR: MANAJEMEN RISIKO & KOREKSI
with st.sidebar:
    st.header("⚙️ Trading Parameters")
    
    st.subheader("💰 Money Management")
    balance = st.number_input("Account Balance ($)", value=1000, step=100)
    risk_per_trade = st.slider("Risk per Trade (%)", 0.5, 3.0, 1.0) / 100
    
    st.markdown("---")
    
    st.subheader("🧠 Intelligence Correction")
    if st.session_state["previous_analysis"]:
        st.success("✅ Memori Analisis Sebelumnya Aktif (Auto-Correction Mode).")
        if st.button("🗑️ Reset Memori AI"):
            st.session_state["previous_analysis"] = None
            st.rerun()
    else:
        st.info("💡 AI belajar dari evaluasi trading Anda sebelumnya di sini.")

    user_correction = st.text_area(
        "Review Trading Sebelumnya:",
        placeholder="Contoh: Analisis kemarin meleset karena ada berita mendadak...",
        height=150
    )
    if st.button("Simpan Evaluasi"):
        st.toast("Evaluasi tersimpan untuk sesi ini.")

# 4. AREA KERJA (MULTI-TIMEFRAME INPUT)
st.subheader("📸 Technical Chart (Multi-Timeframe)")
col_m30, col_h1, col_h4 = st.columns(3)

file_m30 = None
file_h1 = None
file_h4 = None

with col_m30:
    st.markdown("### ⏱️ Time Frame M30")
    file_m30 = st.file_uploader("Upload Chart M30", type=["jpg", "png", "jpeg"], key="m30")
    if file_m30:
        img_m30 = Image.open(file_m30)
        st.image(img_m30, use_container_width=True)

with col_h1:
    st.markdown("### ⏱️ Time Frame H1")
    file_h1 = st.file_uploader("Upload Chart H1", type=["jpg", "png", "jpeg"], key="h1")
    if file_h1:
        img_h1 = Image.open(file_h1)
        st.image(img_h1, use_container_width=True)

with col_h4:
    st.markdown("### ⏱️ Time Frame H4")
    file_h4 = st.file_uploader("Upload Chart H4", type=["jpg", "png", "jpeg"], key="h4")
    if file_h4:
        img_h4 = Image.open(file_h4)
        st.image(img_h4, use_container_width=True)

st.markdown("---")
st.subheader("🌐 Smart Analysis Context")
st.write(f"📅 **Tanggal:** {datetime.date.today()}")
st.markdown("""
**Fitur Otomatis Aktif:**
- ✅ Pencarian Kalender Ekonomi (News)
- ✅ Sinkronisasi TA + FA
- ✅ Perhitungan Lot berdasarkan Risiko
- ✅ Evaluasi Strategi Berkelanjutan (Auto-Correction Multi-TF)
""")

# 5. EKSEKUSI ANALISIS
if st.button("🚀 JALANKAN FUSION ANALYSIS"):
    if file_m30 or file_h1 or file_h4:
        with st.spinner("AI sedang mencari berita fundamental dan menganalisis chart..."):
            try:
                visual_inputs = []
                image_descriptions = "Gambar yang dilampirkan terdiri dari:\n"
                
                if file_m30:
                    visual_inputs.append(img_m30)
                    image_descriptions += "- Gambar Chart Time Frame M30\n"
                if file_h1:
                    visual_inputs.append(img_h1)
                    image_descriptions += "- Gambar Chart Time Frame H1\n"
                if file_h4:
                    visual_inputs.append(img_h4)
                    image_descriptions += "- Gambar Chart Time Frame H4\n"

                if st.session_state["previous_analysis"]:
                    memory_context = f"""
                    [MEMORI ANALISIS TRADING SEBELUMNYA]:
                    Kamu telah memberikan analisis ini pada sesi sebelumnya:
                    ---
                    {st.session_state['previous_analysis']}
                    ---
                    Tugas tambahanmu sekarang: Bandingkan kondisi chart baru yang di-upload saat ini dengan saran 'Entry, TP, dan SL' yang kamu berikan sebelumnya. Deteksi apakah saranmu kemarin akurat atau meleset (misal: terkena SL duluan sebelum TP, atau entry terlalu cepat). Tulis evaluasi koreksi dirimu ini di bagian awal laporan!
                    """
                else:
                    memory_context = "Tidak ada history trading sebelumnya. Ini adalah analisa perdana."

                manual_feedback = f"\nKoreksi Manual User: {user_correction}" if user_correction else ""

                prompt = f"""
                Bertindaklah sebagai Senior Trader XAU/USD dengan win rate 90%. 
                
                {image_descriptions}
                
                Gabungkan data berikut:
                1. EVALUASI STRATEGI LALU: {memory_context} {manual_feedback}
                2. FUNDAMENTAL: Cari data kalender ekonomi terbaru hari ini dan minggu ini (USD/XAU).
                3. TEKNIKAL: Analisis pola chart dari gambar-gambar yang diberikan berdasarkan korelasi Multi-Timeframe.
                
                OUTPUT YANG DIBUTUHKAN:
                - Analisis Detail (Teknikal & Fundamental).
                - Rekomendasi Entry, Take Profit, dan Stop Loss yang logis.
                - Probabilitas keberhasilan (0-100%).
                - Estimasi jarak Stop Loss dalam Pips (Format: "SL_PIPS: [angka]").
                - Skor Sentimen Pasar (Format: "SKOR_BULLISH: [angka]").
                """
                
                api_payload = [prompt] + visual_inputs
                response = model.generate_content(api_payload)
                full_text = response.text
                
                st.session_state["previous_analysis"] = full_text
                
                st.markdown("---")
                st.markdown("### 📊 Laporan Strategi Profesional")
                st.write(full_text)
                
                st.markdown("---")
                st.markdown("### 🛡️ Risk & Sentiment Metrics")
                res_col1, res_col2 = st.columns(2)
                
                if "SKOR_BULLISH:" in full_text:
                    try:
                        score = int(full_text.split("SKOR_BULLISH:")[1].strip().split()[0])
                        res_col1.metric("BULLISH CONFIDENCE", f"{score}%")
                        res_col1.progress(score / 100)
                    except: pass
                
                if "SL_PIPS:" in full_text:
                    try:
                        sl_pips = int(full_text.split("SL_PIPS:")[1].strip().split()[0])
                        amount_to_risk = balance * risk_per_trade
                        lot_size = (amount_to_risk / sl_pips) / 10
                        
                        res_col2.metric("REKOMENDASI LOT", f"{lot_size:.2f}")
                        res_col2.warning(f"Proteksi: Resiko Maksimal ${amount_to_risk:.2f} per trade")
                    except:
                        res_col2.error("Gagal menghitung Lot secara otomatis.")

            except Exception as e:
                st.error(f"Terjadi kesalahan saat analisis: {e}")
    else:
        st.warning("Mohon unggah minimal salah satu gambar chart teknikal terlebih dahulu.")