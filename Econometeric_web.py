import streamlit as st
from statistics import mean

# --- Konfigurasi Halaman ---
st.set_page_config(page_title="Simulasi Kebijakan Ekonomi", layout="wide")

# --- CSS Kustom untuk Tampilan Profesional ---
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stMetric { background-color: #ffffff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    .reportview-container .main .block-container { padding-top: 2rem; }
    </style>
    """, unsafe_allow_html=True)

# --- Judul Utama ---
st.title("📊 Analisis Dampak Kebijakan Fiskal & Moneter")
st.markdown("---")

# ==========================================
# SIDEBAR: DATA HISTORIS & DATA AWAL
# ==========================================
st.sidebar.header("📂 Input Data Historis")
st.sidebar.info("Masukkan data 5 tahun terakhir untuk LPE dan Inflasi")

lpe_list = []
inflasi_list = []

col_side1, col_side2 = st.sidebar.columns(2)
for i in range(5):
    with col_side1:
        val_lpe = st.number_input(f"LPE Th-{i+1} (%)", value=4.5 - i * 0.2, key=f"lpe_{i}")
        lpe_list.append(val_lpe)
    with col_side2:
        val_inf = st.number_input(f"Inflasi Th-{i+1} (%)", value=3.0 + i * 0.1, key=f"inf_{i}")
        inflasi_list.append(val_inf)

st.sidebar.markdown("---")
st.sidebar.header("🏗️ Data Ekonomi Awal")
Y_awal = st.sidebar.number_input("Pendapatan Nasional Awal (Triliun)", value=1000.0)
populasi = st.sidebar.number_input("Populasi (Juta)", value=250.0)
tingkat_kemiskinan_awal = st.sidebar.number_input("Tingkat Kemiskinan Awal (Desimal, misal 0.10)", value=0.10, format="%.2f")

# ==========================================
# HALAMAN UTAMA: INPUT KEBIJAKAN
# ==========================================
col1, col2 = st.columns(2)

with col1:
    st.subheader("🏦 Kebijakan Fiskal")
    G_awal = st.number_input("Pengeluaran Pemerintah Awal (Triliun)", value=200.0)
    perubahan_G = st.number_input("Perubahan Pengeluaran (ΔG, Triliun)", value=20.0)
    tax_rate_awal = st.number_input("Tarif Pajak Awal (%)", value=15.0) / 100
    perubahan_tax_rate = st.number_input("Perubahan Tarif Pajak (Δ%)", value=0.0) / 100
    I_awal = st.number_input("Investasi Awal (Triliun)", value=200.0)

with col2:
    st.subheader("💰 Kebijakan Moneter")
    r_awal = st.number_input("Suku Bunga Awal (%)", value=5.0) / 100
    perubahan_r = st.number_input("Perubahan Suku Bunga (Δ%)", value=-2.0) / 100
    cadangan_kas_awal = st.number_input("Rasio Cadangan Kas Awal (%)", value=10.0) / 100
    perubahan_cadangan_kas = st.number_input("Perubahan Cadangan Kas (Δ%)", value=0.0) / 100
    pinjaman_awal = st.number_input("Jumlah Pinjaman Awal (Triliun)", value=500.0)
    perubahan_pinjaman = st.number_input("Perubahan Pinjaman (ΔTriliun)", value=0.0)
    surat_berharga_awal = st.number_input("Surat Berharga Awal (Triliun)", value=100.0)
    perubahan_surat_berharga = st.number_input("Perubahan Surat Berharga (ΔTriliun)", value=0.0)

# ==========================================
# LOGIKA PERHITUNGAN (ENGINE)
# ==========================================
if st.button("🚀 JALANKAN ANALISIS SIMULASI", use_container_width=True):
    
    # Perhitungan Dasar
    lpe_rata = mean(lpe_list)
    inflasi_rata = mean(inflasi_list)

    # Asumsi Koefisien
    b, d_r, d_loan, d_sb, d_crr, sensitivitas_kemiskinan, c_o = 0.8, 20, 0.5, 0.005, 0.8, 0.5, 100

    # Kalkulasi Variabel Baru
    tax_rate_baru = tax_rate_awal + perubahan_tax_rate
    G_baru = G_awal + perubahan_G
    r_efektif = r_awal + perubahan_r + (perubahan_surat_berharga * d_sb)
    pinjaman_baru = pinjaman_awal + perubahan_pinjaman - (perubahan_cadangan_kas * d_crr * pinjaman_awal)

    T_baru = tax_rate_baru * Y_awal
    Yd_baru = Y_awal - T_baru
    C_baru = c_o + b * Yd_baru
    I_baru = I_awal - (r_efektif * d_r) + (pinjaman_baru * d_loan)

    Y_baru = C_baru + I_baru + G_baru

    # Dampak Kesejahteraan
    pendapatan_per_kapita_awal = Y_awal / populasi
    pendapatan_per_kapita_baru = Y_baru / populasi
    persentase_perubahan_pendapatan = ((pendapatan_per_kapita_baru - pendapatan_per_kapita_awal) / pendapatan_per_kapita_awal)
    
    # Kategori Inflasi
    if inflasi_rata > 300: kategori_inflasi, rek_inf = "HYPER INFLASI", "Tindakan darurat moneter harus dilakukan."
    elif inflasi_rata > 100: kategori_inflasi, rek_inf = "INFLASI SANGAT BERAT", "Waspada Krisis, perlu pengetatan moneter agresif."
    elif inflasi_rata > 30: kategori_inflasi, rek_inf = "INFLASI BERAT", "Prioritaskan pengendalian harga."
    elif inflasi_rata > 10: kategori_inflasi, rek_inf = "INFLASI SEDANG", "Perlu pengetatan manajemen pasokan."
    elif inflasi_rata >= 0: kategori_inflasi, rek_inf = "INFLASI RINGAN", "Inflasi terkendali. Fokus pada stabilitas."
    else: kategori_inflasi, rek_inf = "DEFLASI", "Diperlukan stimulus masif."

    # Penyesuaian Kemiskinan
    tingkat_kemiskinan_baru = tingkat_kemiskinan_awal - (persentase_perubahan_pendapatan * sensitivitas_kemiskinan)
    penambahan_kemiskinan_persen = 0
    if inflasi_rata > lpe_rata:
        if inflasi_rata <= 10: penambahan_kemiskinan_persen = 3.0
        elif inflasi_rata <= 30: penambahan_kemiskinan_persen = 5.0
        elif inflasi_rata <= 100: penambahan_kemiskinan_persen = 10.0
        else: penambahan_kemiskinan_persen = 15.0
        tingkat_kemiskinan_baru += penambahan_kemiskinan_persen / 100
    
    tingkat_kemiskinan_baru = max(0, tingkat_kemiskinan_baru)
    perubahan_kemiskinan_poin = (tingkat_kemiskinan_baru - tingkat_kemiskinan_awal) * 100

    # ==========================================
    # DISPLAY HASIL (OUTPUT STREAMLIT)
    # ==========================================
    st.markdown("---")
    st.header("📈 Hasil Analisis Dampak")
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Y Baru (Triliun)", f"Rp {Y_baru:,.2f}", f"{Y_baru-Y_awal:,.2f}")
    m2.metric("Pertumbuhan Pendapatan", f"{persentase_perubahan_pendapatan*100:.2f}%")
    m3.metric("Kemiskinan Baru", f"{tingkat_kemiskinan_baru*100:.2f}%", f"{perubahan_kemiskinan_poin:.2f} pts", delta_color="inverse")
    m4.metric("Kategori Inflasi", kategori_inflasi)

    # Analisis LPE vs Inflasi
    st.info(f"**Analisis LPE vs Inflasi:** " + ("BERHASIL ✅" if lpe_rata > inflasi_rata else "GAGAL ❌"))
    if lpe_rata <= inflasi_rata:
        st.warning(f"Kemiskinan naik otomatis {penambahan_kemiskinan_persen}% karena daya beli tergerus inflasi.")

    # Analisis Kualitatif Naratif
    st.subheader("📋 Kesimpulan & Fenomena Sosial")
    tk_baru_persen = tingkat_kemiskinan_baru * 100
    
    if tk_baru_persen > 20:
        st.error("**KRISIS EKONOMI:** Struktur ekonomi negara terancam runtuh.")
    elif kategori_inflasi == "INFLASI BERAT":
        st.warning("**GONCANGAN SOSIAL:** Kenaikan harga memicu pengangguran masif.")
    elif persentase_perubahan_pendapatan * 100 >= 3.0:
        st.success("**KEBERHASILAN PUNCAK:** Pertumbuhan inklusif dan angka kemiskinan anjlok.")
    else:
        st.info("**DAMPAK NETRAL:** Kebijakan memerlukan sinkronisasi lebih lanjut.")

    st.write(f"**Rekomendasi:** {rek_inf}")

else:
    st.write("Silakan sesuaikan variabel di kiri dan atas, lalu klik tombol analisis.")