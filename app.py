"""Interactive Streamlit presentation UI for the BB84 QKD demo."""

import html
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import streamlit as st

st.set_page_config(
    page_title="BB84 QKD Lab",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded",
)

PROJECT_ROOT = Path(__file__).resolve().parent


def run_simulation(message, eve, noise, threshold, key_length):
    """Run QDK outside Streamlit's rerun thread and return a structured result."""
    command = [
        sys.executable,
        str(PROJECT_ROOT / "ui_worker.py"),
        "--message", message,
        "--eve", str(eve),
        "--noise", str(noise),
        "--threshold", str(threshold),
        "--key-length", str(key_length),
    ]
    completed = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
        check=False,
    )
    if completed.returncode != 0:
        detail = completed.stderr.strip() or "QDK worker failed"
        raise RuntimeError(detail)
    return SimpleNamespace(**json.loads(completed.stdout))

st.markdown(
    """
    <style>
    .stApp { background: #07111f; color: #e5edf7; }
    [data-testid="stSidebar"] { background: #0b1728; border-right: 1px solid #20324a; }
    .hero { padding: 1.4rem 0 1rem; }
    .eyebrow { color: #5eead4; font-size: .78rem; font-weight: 700; letter-spacing: .16em; }
    .hero h1 { color: #f8fafc; font-size: 2.55rem; line-height: 1.05; margin: .35rem 0; }
    .hero p { color: #9fb0c6; max-width: 760px; font-size: 1.02rem; }
    .role { background: linear-gradient(145deg,#101f34,#0b1728); border: 1px solid #253955;
            border-radius: 16px; padding: 1.15rem; min-height: 155px; }
    .role h3 { color: #f8fafc; margin: .2rem 0 .35rem; }
    .role p { color: #9fb0c6; margin: 0; font-size: .9rem; }
    .role .icon { font-size: 1.8rem; }
    .flow { color: #5eead4; text-align: center; padding: 3.1rem 0 0; font-weight: 700; }
    .status-ok, .status-bad { border-radius: 14px; padding: 1rem 1.2rem; margin: .6rem 0 1rem; }
    .status-ok { background:#0b302c; border:1px solid #1b8b77; color:#8ff5df; }
    .status-bad { background:#35151c; border:1px solid #9f3347; color:#ffabb8; }
    .explain { background:#0d1a2c; border-left:3px solid #5eead4; padding:.8rem 1rem;
               border-radius:0 10px 10px 0; color:#bdcadb; }
    div[data-testid="stMetric"] { background:#0d1a2c; border:1px solid #223651;
                                  padding:.8rem; border-radius:12px; }
    .stButton > button { background:#14b8a6; color:#041212; border:0; font-weight:800;
                         border-radius:10px; width:100%; }
    </style>
    """,
    unsafe_allow_html=True,
)


SCENARIOS = {
    "Kênh lý tưởng": {
        "eve": 0.0, "noise": 0.0,
        "description": "Không có Eve, không có nhiễu. QBER kỳ vọng bằng 0%.",
    },
    "Eve chặn 100%": {
        "eve": 1.0, "noise": 0.0,
        "description": "Intercept-resend toàn phần. QBER kỳ vọng tiến gần 25%.",
    },
    "Eve chặn 50%": {
        "eve": 0.5, "noise": 0.0,
        "description": "Eve chặn một nửa qubit. QBER kỳ vọng khoảng 12,5%.",
    },
    "Kênh có nhiễu": {
        "eve": 0.0, "noise": 0.04,
        "description": "Không có Eve nhưng kênh Pauli-X có nhiễu 4%.",
    },
    "Tùy chỉnh": {
        "eve": 0.25, "noise": 0.01,
        "description": "Tự điều chỉnh các tham số để khảo sát giao thức.",
    },
}


with st.sidebar:
    st.title("Điều khiển mô phỏng")
    scenario_name = st.selectbox("Kịch bản", list(SCENARIOS))
    preset = SCENARIOS[scenario_name]
    st.caption(preset["description"])

    custom = scenario_name == "Tùy chỉnh"
    eve_percent = st.slider(
        "Xác suất Eve chặn qubit", 0, 100, round(preset["eve"] * 100), 5,
        format="%d%%", disabled=not custom,
    )
    noise_percent = st.slider(
        "Nhiễu kênh Pauli-X", 0, 25, round(preset["noise"] * 100), 1,
        format="%d%%", disabled=not custom,
    )
    threshold_percent = st.slider("Ngưỡng QBER", 1, 25, 11, 1, format="%d%%")
    eve = eve_percent / 100
    noise = noise_percent / 100
    threshold = threshold_percent / 100
    key_length = st.select_slider("Khóa trước khi băm", [256, 384, 512, 768], value=512)
    message = st.text_input("Thông điệp của Alice", "hello quantum world", max_chars=32)
    run_clicked = st.button("▶ Chạy giao thức BB84", type="primary")

st.markdown(
    """
    <div class="hero">
      <div class="eyebrow">QUANTUM KEY DISTRIBUTION · INTERACTIVE LAB</div>
      <h1>BB84 — nhìn thấy dấu vết của nghe lén</h1>
      <p>Alice và Bob không gửi khóa cho nhau. Họ tạo khóa từ phép đo lượng tử;
      nếu Eve quan sát qubit, QBER sẽ để lại dấu vết có thể đo được.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

alice_col, arrow_one, eve_col, arrow_two, bob_col = st.columns([3, 1, 3, 1, 3])
with alice_col:
    st.markdown(
        '<div class="role"><div class="icon">👩‍💻</div><h3>Alice</h3>'
        '<p>Sinh bit và basis Z/X ngẫu nhiên, sau đó chuẩn bị từng qubit.</p></div>',
        unsafe_allow_html=True,
    )
with arrow_one:
    st.markdown('<div class="flow">qubit →</div>', unsafe_allow_html=True)
with eve_col:
    eve_text = "Chặn và đo qubit" if eve > 0 else "Không can thiệp"
    st.markdown(
        f'<div class="role"><div class="icon">🕵️</div><h3>Eve</h3>'
        f'<p>{eve_text}. Xác suất hiện tại: {eve:.0%}.</p></div>',
        unsafe_allow_html=True,
    )
with arrow_two:
    st.markdown('<div class="flow">→ qubit</div>', unsafe_allow_html=True)
with bob_col:
    st.markdown(
        '<div class="role"><div class="icon">👨‍💻</div><h3>Bob</h3>'
        '<p>Chọn basis Z/X độc lập và đo qubit nhận được từ kênh.</p></div>',
        unsafe_allow_html=True,
    )

st.write("")
intro_tab, result_tab, theory_tab = st.tabs(["Quy trình", "Kết quả mô phỏng", "Giải thích toán"])

with intro_tab:
    steps = st.columns(4)
    steps[0].info("**1 · Chuẩn bị**\n\nAlice mã hóa bit bằng basis Z hoặc X.")
    steps[1].info("**2 · Truyền**\n\nEve có thể chặn và đo trên kênh lượng tử.")
    steps[2].info("**3 · Sàng lọc**\n\nAlice và Bob chỉ giữ vị trí trùng basis.")
    steps[3].info("**4 · Kiểm tra**\n\nCông khai một mẫu để ước lượng QBER.")
    st.markdown(
        '<div class="explain">Nếu QBER vượt ngưỡng, khóa bị hủy trước khi thông điệp '
        'được mã hóa. QKD phân phối khóa; nó không gửi trực tiếp thông điệp bằng qubit.</div>',
        unsafe_allow_html=True,
    )

with theory_tab:
    st.latex(r"QBER_{Eve} = p(Eve) \times \frac{1}{2} \times \frac{1}{2} = \frac{p(Eve)}{4}")
    st.write(
        "Khi Eve chặn 100%, Eve chọn sai basis với xác suất 1/2. Sau một phép đo sai "
        "basis, Bob nhận sai bit với xác suất 1/2, nên QBER tiến gần 25%."
    )
    st.caption("Kết quả thực nghiệm dao động quanh giá trị lý thuyết vì số mẫu hữu hạn.")

with result_tab:
    if not run_clicked:
        st.info("Chọn kịch bản ở thanh bên và nhấn **Chạy giao thức BB84**.")
    else:
        if not message:
            st.error("Thông điệp không được để trống.")
            st.stop()
        if len(message.encode("utf-8")) > 32:
            st.error("Thông điệp phải không quá 32 byte UTF-8.")
            st.stop()

        with st.spinner("Đang mô phỏng kênh lượng tử và đo qubit..."):
            result = run_simulation(message, eve, noise, threshold, key_length)

        if result.success:
            st.markdown(
                f'<div class="status-ok"><b>✓ KHÓA ĐƯỢC CHẤP NHẬN</b><br>{result.reason}</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="status-bad"><b>✕ GIAO THỨC ĐÃ HỦY</b><br>'
                f'{html.escape(result.reason)}</div>',
                unsafe_allow_html=True,
            )

        metrics = st.columns(4)
        metrics[0].metric("Qubit đã truyền", result.total_qubits)
        metrics[1].metric("Sifted key", f"{result.sifted_length} bit")
        metrics[2].metric("QBER thực nghiệm", f"{result.qber:.2%}")
        metrics[3].metric("QBER kỳ vọng", f"{result.expected_qber:.2%}")

        qber_ratio = min(result.qber / threshold, 1.0) if threshold else 1.0
        st.write("**QBER so với ngưỡng an toàn**")
        st.progress(qber_ratio, text=f"{result.qber:.2%} / {threshold:.2%}")

        if result.success:
            left, right = st.columns(2)
            left.text_input("Ciphertext (hex)", result.ciphertext_hex, disabled=True)
            right.text_input("Thông điệp Bob giải mã", result.recovered_message, disabled=True)
            st.caption(f"Dấu vân tay khóa: {result.key_fingerprint}… · Khóa cuối: 256 bit")
        else:
            st.warning("Không tạo ciphertext và không gửi thông điệp vì khóa không an toàn.")

        st.markdown(
            '<div class="explain"><b>Cách giải thích:</b> QBER là tỷ lệ bit Alice và Bob '
            'không giống nhau trong mẫu công khai. Eve càng can thiệp nhiều, xác suất làm '
            'thay đổi trạng thái qubit càng cao.</div>',
            unsafe_allow_html=True,
        )
