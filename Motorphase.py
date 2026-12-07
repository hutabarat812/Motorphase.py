import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime
import math

# ==========================================
# MOTORPHASE PRO
# Industrial Motor Control & Monitoring
# ==========================================

st.set_page_config(
    page_title="MOTORPHASE PRO",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# SESSION STATE
# ==========================================

if "motor" not in st.session_state:
    st.session_state.motor = "STOP"

if "trip" not in st.session_state:
    st.session_state.trip = False

if "notice" not in st.session_state:
    st.session_state.notice = ""

if "history" not in st.session_state:
    st.session_state.history = []

if "logs" not in st.session_state:
    st.session_state.logs = []

if "menu" not in st.session_state:
    st.session_state.menu = "Dashboard"

# ==========================================
# FUNGSI
# ==========================================

def catat_aktivitas(pesan):
    waktu = datetime.now().strftime("%H:%M:%S")
    st.session_state.logs.insert(
        0, {"Waktu": waktu, "Aktivitas": pesan}
    )
    st.session_state.logs = st.session_state.logs[:30]


def ubah_motor(arah):
    if st.session_state.trip:
        st.session_state.notice = (
            "Proteksi aktif! Reset proteksi sebelum menjalankan motor."
        )
        return

    if arah == "FORWARD" and st.session_state.motor == "REVERSE":
        st.session_state.notice = (
            "Hentikan motor terlebih dahulu sebelum memilih Forward."
        )
        return

    if arah == "REVERSE" and st.session_state.motor == "FORWARD":
        st.session_state.notice = (
            "Hentikan motor terlebih dahulu sebelum memilih Reverse."
        )
        return

    st.session_state.motor = arah
    st.session_state.notice = ""
    catat_aktivitas("Motor dijalankan: " + arah)


def hentikan_motor():
    st.session_state.motor = "STOP"
    st.session_state.notice = ""
    catat_aktivitas("Motor dihentikan")


def emergency_stop():
    st.session_state.motor = "STOP"
    st.session_state.trip = True
    st.session_state.notice = "EMERGENCY STOP AKTIF!"
    catat_aktivitas("EMERGENCY STOP")


def reset_proteksi():
    st.session_state.trip = False
    st.session_state.motor = "STOP"
    st.session_state.notice = ""
    catat_aktivitas("Proteksi di-reset")


# ==========================================
# PERHITUNGAN SIMULASI
# ==========================================

motor = st.session_state.motor

tegangan = 380
frekuensi = 50

if motor == "STOP" or st.session_state.trip:
    arus = 0.0
    rpm = 0
    daya = 0.0
elif motor == "FORWARD":
    arus = 2.4
    rpm = 1450
    daya = math.sqrt(3) * tegangan * arus * 0.8 / 1000
else:
    arus = 2.4
    rpm = -1450
    daya = math.sqrt(3) * tegangan * arus * 0.8 / 1000

# Simpan data monitoring ketika kondisi berubah
if not st.session_state.history or (
    st.session_state.history[-1]["Status"] != motor
):
    st.session_state.history.append({
        "Waktu": datetime.now().strftime("%H:%M:%S"),
        "Arus": arus,
        "RPM": abs(rpm),
        "Status": motor
    })

st.session_state.history = st.session_state.history[-20:]

# ==========================================
# CSS
# ==========================================

st.markdown("""
<style>
.stApp {
    background: #071321;
    color: #eaf2ff;
}
[data-testid="stSidebar"] {
    background: #0c1c30;
    border-right: 1px solid #203b59;
}
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
    max-width: 1600px;
}
h1, h2, h3, p, label {
    color: #eaf2ff !important;
}
small {
    color: #9cb1c9;
}
.metric-box {
    background: linear-gradient(145deg,#142c47,#102239);
    border: 1px solid #254765;
    border-radius: 14px;
    padding: 18px;
    min-height: 120px;
}
.metric-label {
    color: #9cb6d2;
    font-size: 13px;
    letter-spacing: 1px;
}
.metric-number {
    font-size: 29px;
    font-weight: 750;
    color: #ffffff;
    margin-top: 12px;
}
.panel {
    background: #10243a;
    border: 1px solid #25415e;
    border-radius: 14px;
    padding: 20px;
    margin-bottom: 15px;
}
.status-pill {
    display: inline-block;
    padding: 8px 14px;
    border-radius: 7px;
    font-size: 13px;
    font-weight: bold;
}
.phase {
    display: inline-block;
    background: #123b36;
    color: #54efb0;
    padding: 10px 16px;
    margin: 4px;
    border-radius: 8px;
    font-weight: bold;
}
.info-text {
    color: #9cb6d2;
    font-size: 13px;
}
div.stButton > button {
    border-radius: 9px;
    min-height: 45px;
    font-weight: bold;
    border: 1px solid #31577a;
}
div[data-testid="stMetric"] {
    background: #142c47;
    border: 1px solid #254765;
    padding: 12px;
    border-radius: 10px;
}
hr {
    border-color: #25415e;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:
    st.markdown("# ⚡ MOTORPHASE")
    st.caption("INDUSTRIAL CONTROL SYSTEM")
    st.divider()

    st.markdown("### NAVIGATION")

    menu = st.radio(
        "Pilih halaman",
        ["Dashboard", "Motor Control", "Diagram",
         "Monitoring", "Riwayat", "About"],
        label_visibility="collapsed",
        index=[
            "Dashboard", "Motor Control", "Diagram",
            "Monitoring", "Riwayat", "About"
        ].index(st.session_state.menu)
    )

    st.session_state.menu = menu

    st.divider()
    st.markdown("### SYSTEM STATUS")

    if st.session_state.trip:
        st.error("PROTECTION TRIP")
    elif motor == "STOP":
        st.warning("MOTOR STANDBY")
    else:
        st.success("SYSTEM RUNNING")

    st.caption("MOTORPHASE PRO v2.0")
    st.caption("Educational Simulation")

# ==========================================
# HEADER
# ==========================================

kiri, kanan = st.columns([3, 1])

with kiri:
    st.title("⚡ MOTORPHASE PRO")
    st.caption(
        "THREE PHASE INDUCTION MOTOR | FORWARD & REVERSE CONTROL"
    )

with kanan:
    st.markdown(
        "<p style='text-align:right;color:#9cb6d2'>"
        "● SIMULATION MODE<br>CONTROL SYSTEM ONLINE</p>",
        unsafe_allow_html=True
    )

if st.session_state.trip:
    st.error("⚠️ PROTEKSI AKTIF — MOTOR DIHENTIKAN")

if st.session_state.notice:
    st.warning(st.session_state.notice)

st.divider()

# ==========================================
# DASHBOARD
# ==========================================

if menu == "Dashboard":

    st.subheader("SYSTEM OVERVIEW")

    # Status
    if st.session_state.trip:
        warna = "#ff5364"
        status = "PROTECTION TRIP"
    elif motor == "FORWARD":
        warna = "#27d99a"
        status = "RUNNING FORWARD"
    elif motor == "REVERSE":
        warna = "#43a6ff"
        status = "RUNNING REVERSE"
    else:
        warna = "#f5b942"
        status = "STANDBY"

    st.markdown(
        f'<span class="status-pill" style="background:{warna};'
        f'color:#071321;">● {status}</span>',
        unsafe_allow_html=True
    )

    st.write("")

    # Kartu monitoring
    a, b, c, d = st.columns(4)

    with a:
        st.markdown(f"""
        <div class="metric-box">
        <div class="metric-label">VOLTAGE</div>
        <div class="metric-number">{tegangan} V</div>
        <div class="info-text">Three phase</div>
        </div>
        """, unsafe_allow_html=True)

    with b:
        st.markdown(f"""
        <div class="metric-box">
        <div class="metric-label">CURRENT</div>
        <div class="metric-number">{arus:.1f} A</div>
        <div class="info-text">Motor current</div>
        </div>
        """, unsafe_allow_html=True)

    with c:
        st.markdown(f"""
        <div class="metric-box">
        <div class="metric-label">SPEED</div>
        <div class="metric-number">{abs(rpm)} RPM</div>
        <div class="info-text">Motor rotation</div>
        </div>
        """, unsafe_allow_html=True)

    with d:
        st.markdown(f"""
        <div class="metric-box">
        <div class="metric-label">POWER</div>
        <div class="metric-number">{daya:.2f} kW</div>
        <div class="info-text">Estimated power</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    kiri, kanan = st.columns([1.2, 1])

    with kiri:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("MOTOR VISUALIZATION")

        animasi = motor != "STOP" and not st.session_state.trip

        components.html(f"""
        <html>
        <body style="background:#10243a;color:white;
                     text-align:center;font-family:Arial;">
        <style>
        .rotor {{
            width:145px;height:145px;
            border:10px solid #2695ed;
            border-radius:50%;
            margin:20px auto;
            display:flex;align-items:center;
            justify-content:center;
            color:#70caff;font-size:52px;
            box-shadow:0 0 25px #147acb;
            animation:{'spin 2s linear infinite' if animasi else 'none'};
        }}
        @keyframes spin {{
            from {{transform:rotate(0deg)}}
            to {{transform:rotate(360deg)}}
        }}
        </style>
        <div class="rotor">⚙</div>
        <h2>{motor}</h2>
        <p>{'Motor sedang berputar' if animasi else 'Motor berhenti'}</p>
        </body>
        </html>
        """, height=245)

        st.markdown("</div>", unsafe_allow_html=True)

    with kanan:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("PHASE INDICATOR")

        st.markdown("""
        <span class="phase">R ● NORMAL</span>
        <span class="phase">S ● NORMAL</span>
        <span class="phase">T ● NORMAL</span>
        """, unsafe_allow_html=True)

        st.divider()
        st.subheader("CONTACTOR STATUS")

        st.write(
            "KM1 - Forward:",
            "🟢 ACTIVE" if motor == "FORWARD" else "⚪ OFF"
        )
        st.progress(1.0 if motor == "FORWARD" else 0.0)

        st.write(
            "KM2 - Reverse:",
            "🔵 ACTIVE" if motor == "REVERSE" else "⚪ OFF"
        )
        st.progress(1.0 if motor == "REVERSE" else 0.0)

        st.markdown("</div>", unsafe_allow_html=True)

    st.subheader("QUICK CONTROL")

    a, b, c = st.columns(3)

    with a:
        if st.button("▶ FORWARD", use_container_width=True):
            ubah_motor("FORWARD")
            st.rerun()

    with b:
        if st.button("◀ REVERSE", use_container_width=True):
            ubah_motor("REVERSE")
            st.rerun()

    with c:
        if st.button("■ STOP", use_container_width=True):
            hentikan_motor()
            st.rerun()

# ==========================================
# MOTOR CONTROL
# ==========================================

elif menu == "Motor Control":

    st.subheader("MOTOR CONTROL CENTER")
    st.caption("Kontrol arah putaran motor induksi tiga fasa")

    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.subheader("OPERATING COMMAND")

    a, b, c = st.columns(3)

    with a:
        if st.button("▶ FORWARD", use_container_width=True):
            ubah_motor("FORWARD")
            st.rerun()

    with b:
        if st.button("◀ REVERSE", use_container_width=True):
            ubah_motor("REVERSE")
            st.rerun()

    with c:
        if st.button("■ STOP", use_container_width=True):
            hentikan_motor()
            st.rerun()

    st.divider()
    st.write("Status motor:", motor)
    st.write("Arah putaran:", motor)

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.subheader("PROTECTION CONTROL")

    a, b = st.columns(2)

    with a:
        if st.button("🚨 EMERGENCY STOP", use_container_width=True):
            emergency_stop()
            st.rerun()

    with b:
        if st.button("↻ RESET PROTECTION", use_container_width=True):
            reset_proteksi()
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

    st.warning(
        "Emergency Stop pada aplikasi ini hanya simulasi perangkat lunak."
    )

# ==========================================
# DIAGRAM
# ==========================================

elif menu == "Diagram":

    st.subheader("ELECTRICAL WIRING DIAGRAM")

    tab1, tab2, tab3 = st.tabs([
        "Power Circuit", "Control Circuit", "Komponen"
    ])

    with tab1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("RANGKAIAN DAYA")

        st.code("""
 SUMBER 3 FASA
 L1      L2      L3
 |       |       |
 +-------+-------+
         |
   KONTAKTOR
   KM1 / KM2
         |
    OVERLOAD
      RELAY
         |
   MOTOR 3 FASA
      U V W

 KM1 = Forward Contactor
 KM2 = Reverse Contactor

 Reverse dilakukan dengan menukar
 dua dari tiga urutan fasa.
        """)
        st.markdown("</div>", unsafe_allow_html=True)

    with tab2:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("RANGKAIAN KONTROL")

        st.code("""
 FORWARD:

 L -- STOP NC -- TOR NC -- KM2 NC --+
                                     +-- START FWD NO -- KM1
                                     |
                                     +-- KM1 NO --------+

 REVERSE:

 L -- STOP NC -- TOR NC -- KM1 NC --+
                                     +-- START REV NO -- KM2
                                     |
                                     +-- KM2 NO --------+

 N -----------------------------------------------

 NC = Normally Closed
 NO = Normally Open
        """)
        st.markdown("</div>", unsafe_allow_html=True)

    with tab3:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("KOMPONEN UTAMA")

        st.write("1. MCB: pengaman hubung singkat dan arus lebih sesuai spesifikasinya.")
        st.write("2. Kontaktor KM1: menghubungkan rangkaian Forward.")
        st.write("3. Kontaktor KM2: menghubungkan rangkaian Reverse.")
        st.write("4. Thermal Overload Relay: melindungi motor dari beban lebih.")
        st.write("5. Push Button: memberikan perintah Start dan Stop.")
        st.write("6. Motor induksi 3 fasa: mengubah energi listrik menjadi energi mekanik.")

        st.markdown("</div>", unsafe_allow_html=True)

    st.warning(
        "Diagram merupakan ilustrasi pembelajaran, bukan gambar kerja "
        "siap instalasi. Rangkaian nyata membutuhkan interlock listrik "
        "dan mekanis, proteksi, serta pemeriksaan teknisi kompeten."
    )

# ==========================================
# MONITORING
# ==========================================

elif menu == "Monitoring":

    st.subheader("MOTOR PERFORMANCE MONITORING")
    st.caption("Data berikut adalah data simulasi, bukan sensor langsung.")

    a, b = st.columns(2)

    with a:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("CURRENT MONITORING")
        st.metric("Arus motor", f"{arus:.2f} A")
        st.metric("Tegangan", f"{tegangan} V")
        st.metric("Frekuensi", f"{frekuensi} Hz")
        st.markdown("</div>", unsafe_allow_html=True)

    with b:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("SPEED MONITORING")
        st.metric("Kecepatan motor", f"{abs(rpm)} RPM")
        st.metric("Arah putaran", motor)
        st.metric("Daya perkiraan", f"{daya:.2f} kW")
        st.markdown("</div>", unsafe_allow_html=True)

    st.subheader("CURRENT HISTORY")

    if st.session_state.history:
        st.line_chart(
            st.session_state.history,
            x="Waktu",
            y="Arus"
        )

        st.subheader("SPEED HISTORY")
        st.line_chart(
            st.session_state.history,
            x="Waktu",
            y="RPM"
        )
    else:
        st.info("Belum ada data monitoring.")

    st.caption(
        "Grafik bertambah ketika kondisi motor berubah. "
        "Nilai pengukuran masih berupa simulasi."
    )

# ==========================================
# RIWAYAT
# ==========================================

elif menu == "Riwayat":

    st.subheader("OPERATION HISTORY")
    st.caption("Catatan aktivitas selama aplikasi digunakan.")

    if st.session_state.logs:
        st.dataframe(
            st.session_state.logs,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Belum ada aktivitas motor.")

    if st.button("HAPUS RIWAYAT"):
        st.session_state.logs = []
        st.rerun()

# ==========================================
# ABOUT
# ==========================================

elif menu == "About":

    st.subheader("ABOUT MOTORPHASE PRO")

    st.markdown("""
    <div class="panel">
    <h2>⚡ MOTORPHASE PRO</h2>
    <p>
    Industrial Motor Control and Monitoring System
    </p>
    <p>
    Aplikasi simulasi pembelajaran untuk memahami
    sistem pengasutan motor induksi tiga fasa
    menggunakan metode Forward dan Reverse.
    </p>
    <h3>MAIN FEATURES</h3>
    <ul>
    <li>Forward, Reverse, dan Stop Control</li>
    <li>Motor Rotation Visualization</li>
    <li>Electrical Power Circuit Diagram</li>
    <li>Control Circuit Diagram</li>
    <li>Voltage, Current, RPM, dan Power Monitoring</li>
    <li>Emergency Stop dan Protection Simulation</li>
    <li>Operation History</li>
    </ul>
    <p>Developed with Python and Streamlit.</p>
    </div>
    """, unsafe_allow_html=True)

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    "<p style='text-align:center;color:#7892ae;font-size:12px'>"
    "MOTORPHASE PRO v2.0 | THREE PHASE MOTOR SIMULATOR"
    "</p>",
    unsafe_allow_html=True
)
