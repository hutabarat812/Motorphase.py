import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime
import math

st.set_page_config(page_title="MOTORPHASE PRO", page_icon="⚡", layout="wide", initial_sidebar_state="collapsed")

defaults = {"motor": "STOP", "trip": False, "logs": [], "history": [], "notice": ""}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

def log_event(message):
    st.session_state.logs.insert(0, {"Waktu": datetime.now().strftime("%d-%m-%Y %H:%M:%S"), "Aktivitas": message})
    st.session_state.logs = st.session_state.logs[:100]

def start_motor(direction):
    if st.session_state.trip:
        st.session_state.notice = "Proteksi aktif. Reset proteksi sebelum menjalankan motor."
        return
    if st.session_state.motor not in ("STOP", direction):
        st.session_state.notice = "Tekan STOP terlebih dahulu sebelum mengganti arah putaran."
        return
    if st.session_state.motor != direction:
        st.session_state.motor = direction
        log_event(f"Motor dijalankan: {direction}")
    st.session_state.notice = ""

def stop_motor():
    if st.session_state.motor != "STOP":
        log_event("Motor dihentikan")
    st.session_state.motor = "STOP"
    st.session_state.notice = ""

def emergency_stop():
    st.session_state.motor = "STOP"
    st.session_state.trip = True
    st.session_state.notice = "EMERGENCY STOP SIMULASI AKTIF"
    log_event("Emergency Stop diaktifkan")

def reset_protection():
    st.session_state.trip = False
    st.session_state.motor = "STOP"
    st.session_state.notice = ""
    log_event("Proteksi di-reset")

st.markdown("""
<style>
:root { color-scheme: dark; }
.stApp { background: radial-gradient(circle at top right, #142d49 0, #081525 48%, #06111e 100%); color: #eaf2ff; }
[data-testid="stHeader"] { background: rgba(5,16,29,.82); }
[data-testid="stSidebar"] { background: #0b1c30; }
.block-container { max-width: 1500px; padding-top: 1.2rem; padding-bottom: 2rem; }
h1,h2,h3,h4,p,label { color: #eaf2ff !important; }
.panel { background: linear-gradient(145deg,#122a43,#0e2035); border: 1px solid #24415f; border-radius: 15px; padding: 18px; margin-bottom: 14px; }
.metric-card { background: linear-gradient(145deg,#163452,#10243a); border: 1px solid #2a4d6c; border-radius: 14px; padding: 16px; min-height: 112px; }
.metric-label { color:#9eb8d2; font-size: .76rem; letter-spacing:1px; }
.metric-value { color:#fff; font-size: clamp(1.45rem,3vw,2rem); font-weight:800; margin-top:8px; }
.pill { display:inline-block; padding:7px 12px; border-radius:8px; font-size:.8rem; font-weight:800; }
.phase { display:inline-block; margin:4px; padding:9px 13px; border-radius:8px; background:#123b36; color:#63efb6; font-weight:800; }
div.stButton > button { border-radius:10px; min-height:44px; font-weight:750; border:1px solid #315777; }
div[data-testid="stMetric"] { background:#142c46; border:1px solid #294866; border-radius:11px; padding:12px; }
[data-testid="stDataFrame"] { border:1px solid #294866; border-radius:10px; }
hr { border-color:#28425e; }
@media (max-width: 700px) {
.block-container { padding: .8rem .7rem 1.5rem .7rem; }
.panel { padding:13px; }
h1 { font-size:1.75rem !important; }
h2 { font-size:1.3rem !important; }
.metric-card { min-height:95px; padding:12px; }
.metric-label { font-size:.68rem; }
}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("# ⚡ MOTORPHASE")
    st.caption("INDUSTRIAL MOTOR SIMULATOR")
    page = st.radio("NAVIGASI", ["Dashboard", "Kontrol Motor", "Diagram", "Monitoring", "Riwayat", "Tentang"])
    st.divider()
    if st.session_state.trip:
        st.error("PROTECTION TRIP")
    elif st.session_state.motor == "STOP":
        st.warning("MOTOR STANDBY")
    else:
        st.success("SYSTEM RUNNING")
    st.caption("PRO v2.1 • Mobile responsive")

motor = st.session_state.motor
trip = st.session_state.trip
voltage, frequency = 380.0, 50.0
current = 0.0 if motor == "STOP" or trip else 2.4
rpm = 0 if motor == "STOP" or trip else 1450
power_kw = math.sqrt(3) * voltage * current * 0.8 / 1000

snapshot_key = (motor, trip)
if st.session_state.get("last_snapshot") != snapshot_key:
    st.session_state.history.append({"Waktu": datetime.now().strftime("%H:%M:%S"), "Arus (A)": current, "Kecepatan (RPM)": rpm})
    st.session_state.history = st.session_state.history[-30:]
    st.session_state.last_snapshot = snapshot_key

head1, head2 = st.columns([3, 1])
with head1:
    st.title("⚡ MOTORPHASE PRO")
    st.caption("THREE-PHASE INDUCTION MOTOR • FORWARD / REVERSE")
with head2:
    st.markdown("<div style='text-align:right;color:#9eb8d2;font-size:.8rem'>● SIMULATION MODE<br>WEB ACCESS READY</div>", unsafe_allow_html=True)

if trip:
    st.error("⚠️ PROTEKSI AKTIF — MOTOR DIHENTIKAN")
elif st.session_state.notice:
    st.warning(st.session_state.notice)
st.divider()

if page == "Dashboard":
    st.subheader("SYSTEM OVERVIEW")
    if trip:
        color, status = "#ff6474", "PROTECTION TRIP"
    elif motor == "FORWARD":
        color, status = "#38dfa6", "RUNNING FORWARD"
    elif motor == "REVERSE":
        color, status = "#56b5ff", "RUNNING REVERSE"
    else:
        color, status = "#ffc45c", "STANDBY"
    st.markdown(f'<span class="pill" style="background:{color};color:#071321">● {status}</span>', unsafe_allow_html=True)
    cols = st.columns(4)
    metrics = [("VOLTAGE", f"{voltage:.0f} V"), ("CURRENT", f"{current:.1f} A"), ("SPEED", f"{rpm} RPM"), ("POWER (EST.)", f"{power_kw:.2f} kW")]
    for col, (label, value) in zip(cols, metrics):
        with col:
            st.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>', unsafe_allow_html=True)
    left, right = st.columns([1.1, 1])
    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("MOTOR VISUALIZATION")
        active = motor != "STOP" and not trip
        components.html(f"""<html><body style="margin:0;background:#122a43;color:#fff;text-align:center;font-family:Arial">
<style>.rotor{{width:130px;height:130px;border:9px solid #2998ef;border-radius:50%;margin:14px auto;display:flex;align-items:center;justify-content:center;font-size:48px;color:#75caff;box-shadow:0 0 24px #147acb;animation:{'spin 2s linear infinite' if active else 'none'};}}@keyframes spin{{to{{transform:rotate(360deg)}}}}</style>
<div class="rotor">⚙</div><h2>{motor}</h2><p>{'Motor sedang berputar' if active else 'Motor berhenti'}</p></body></html>""", height=225)
        st.markdown("</div>", unsafe_allow_html=True)
    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("PHASE INDICATOR")
        st.markdown('<span class="phase">R ● NORMAL</span><span class="phase">S ● NORMAL</span><span class="phase">T ● NORMAL</span>', unsafe_allow_html=True)
        st.divider()
        st.subheader("CONTACTOR STATUS")
        st.write("KM1 — Forward:", "🟢 ACTIVE" if motor == "FORWARD" else "⚪ OFF")
        st.progress(1.0 if motor == "FORWARD" else 0.0)
        st.write("KM2 — Reverse:", "🔵 ACTIVE" if motor == "REVERSE" else "⚪ OFF")
        st.progress(1.0 if motor == "REVERSE" else 0.0)
        st.markdown("</div>", unsafe_allow_html=True)
    st.subheader("QUICK CONTROL")
    a,b,c = st.columns(3)
    with a:
        if st.button("▶ FORWARD", use_container_width=True): start_motor("FORWARD"); st.rerun()
    with b:
        if st.button("◀ REVERSE", use_container_width=True): start_motor("REVERSE"); st.rerun()
    with c:
        if st.button("■ STOP", use_container_width=True): stop_motor(); st.rerun()

elif page == "Kontrol Motor":
    st.subheader("MOTOR CONTROL CENTER")
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.write("Pilih arah putaran. Untuk mengubah arah, hentikan motor terlebih dahulu.")
    a,b,c = st.columns(3)
    with a:
        if st.button("▶ FORWARD", use_container_width=True): start_motor("FORWARD"); st.rerun()
    with b:
        if st.button("◀ REVERSE", use_container_width=True): start_motor("REVERSE"); st.rerun()
    with c:
        if st.button("■ STOP", use_container_width=True): stop_motor(); st.rerun()
    st.divider()
    st.write("Status:", motor)
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.subheader("PROTECTION SIMULATION")
    x,y = st.columns(2)
    with x:
        if st.button("🚨 EMERGENCY STOP", use_container_width=True): emergency_stop(); st.rerun()
    with y:
        if st.button("↻ RESET PROTECTION", use_container_width=True): reset_protection(); st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
    st.warning("Tombol proteksi ini hanya simulasi perangkat lunak, bukan emergency stop perangkat keras.")

elif page == "Diagram":
    st.subheader("ELECTRICAL DIAGRAM")
    t1,t2,t3 = st.tabs(["Rangkaian Daya","Rangkaian Kontrol","Komponen"])
    with t1:
        st.code("""SUMBER 3 FASA
 L1       L2       L3
  |        |        |
  +--------+--------+
           |
    KONTAKTOR KM1 / KM2
           |
       OVERLOAD
         RELAY
           |
      MOTOR 3 FASA
         U V W

KM1 = kontaktor Forward
KM2 = kontaktor Reverse
Reverse: menukar dua dari tiga fasa.""")
    with t2:
        st.code("""FORWARD:
L -- STOP NC -- TOR NC -- KM2 NC --+-- START FWD NO -- KM1
                                   +-- KM1 NO --------+

REVERSE:
L -- STOP NC -- TOR NC -- KM1 NC --+-- START REV NO -- KM2
                                   +-- KM2 NO --------+

N ------------------------------------------------------

NC = Normally Closed | NO = Normally Open""")
    with t3:
        st.write("**MCB:** proteksi hubung singkat dan arus lebih sesuai spesifikasi.")
        st.write("**KM1:** kontaktor arah Forward.")
        st.write("**KM2:** kontaktor arah Reverse.")
        st.write("**TOR:** thermal overload relay.")
        st.write("**Push button:** perintah Start dan Stop.")
        st.write("**Motor induksi:** mengubah energi listrik menjadi energi mekanik.")
    st.warning("Diagram ini untuk pembelajaran, bukan gambar kerja siap instalasi. Rangkaian nyata memerlukan interlock listrik dan mekanis serta pemeriksaan teknisi kompeten.")

elif page == "Monitoring":
    st.subheader("PERFORMANCE MONITORING")
    st.caption("Semua nilai pada versi ini adalah simulasi, bukan pembacaan sensor.")
    a,b,c = st.columns(3)
    a.metric("Tegangan", f"{voltage:.0f} V")
    b.metric("Arus", f"{current:.1f} A")
    c.metric("Frekuensi", f"{frequency:.0f} Hz")
    d,e = st.columns(2)
    d.metric("Kecepatan", f"{rpm} RPM")
    e.metric("Daya perkiraan", f"{power_kw:.2f} kW")
    if st.session_state.history:
        st.subheader("Grafik arus")
        st.line_chart(st.session_state.history, x="Waktu", y="Arus (A)")
        st.subheader("Grafik kecepatan")
        st.line_chart(st.session_state.history, x="Waktu", y="Kecepatan (RPM)")

elif page == "Riwayat":
    st.subheader("OPERATION HISTORY")
    if st.session_state.logs:
        st.dataframe(st.session_state.logs, use_container_width=True, hide_index=True)
    else:
        st.info("Belum ada aktivitas. Jalankan kontrol motor untuk membuat catatan.")
    if st.button("Hapus riwayat"):
        st.session_state.logs = []
        st.rerun()

elif page == "Tentang":
    st.subheader("ABOUT MOTORPHASE PRO")
    st.markdown("""
<div class="panel">
<h2>⚡ MOTORPHASE PRO</h2>
<p>Simulasi pembelajaran pengendalian motor induksi tiga fasa Forward-Reverse.</p>
<ul>
<li>Kontrol Forward, Reverse, dan Stop</li><li>Visualisasi putaran motor</li><li>Indikator fasa dan status kontaktor</li>
<li>Diagram daya dan kontrol</li><li>Monitoring tegangan, arus, RPM, dan daya perkiraan</li><li>Simulasi proteksi dan riwayat operasi</li>
</ul><p>Built with Python and Streamlit.</p>
</div>
""", unsafe_allow_html=True)

st.divider()
st.caption("MOTORPHASE PRO v2.1 • Educational simulation • Mobile responsive")
