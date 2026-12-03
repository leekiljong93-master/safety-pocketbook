import base64
import html
import json
from pathlib import Path

import streamlit as st

# ---------------------------------------------------------------------------
# Paths & Constants
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "handbook_data.json"
IMAGES_DIR = BASE_DIR / "images"
PDF_PATH = BASE_DIR / "assets" / "Safety_Pocketbook_B7_Web.pdf"
CI_LOGO_PATH = IMAGES_DIR / "posco_international_ci_transparent.png"
BACK_COVER_PATH = IMAGES_DIR / "back_cover.jpg"

RISK_META = {
    "Critical": {
        "label_ko": "치명적 위험",
        "badge": "CRITICAL RISK",
        "color": "#dc2626",
        "bg": "#fef2f2",
        "border": "#fca5a5",
        "desc": "사망·중대재해 직결 위험 (밀폐질식, 붕괴, 감전 등)",
        "action": "작업 즉시 중지권 발동, 안전조치 선행, 관리감독자 입회 필수",
    },
    "High": {
        "label_ko": "고위험",
        "badge": "HIGH RISK",
        "color": "#ea580c",
        "bg": "#fff7ed",
        "border": "#fdba74",
        "desc": "영구장애·대형사고 위험 (고소추락, 화기, 크레인 등)",
        "action": "작업허가서(PTW) 승인, 전용 보호구 완비, 2인 1조 작업 준수",
    },
    "Medium": {
        "label_ko": "중위험",
        "badge": "MEDIUM RISK",
        "color": "#2563eb",
        "bg": "#eff6ff",
        "border": "#93c5fd",
        "desc": "협착(끼임)·전도(넘어짐)·유해물질 신체 부상 위험",
        "action": "표준절차(SOP) 준수, 안전보호구 착용 확인, 정기적 환기 및 점검",
    },
    "Low": {
        "label_ko": "저위험 / 관리",
        "badge": "LOW RISK",
        "color": "#059669",
        "bg": "#ecfdf5",
        "border": "#6ee7b7",
        "desc": "일상 점검, 경미한 위험, 환경 정리 및 정기 행정 관리",
        "action": "기본 보호구 착용, 작업 전·후 5S 정리정돈, 주기적 이상 유무 점검",
    },
}

PART_GROUPS = [
    {
        "title": "1. 기초 · 공통 고위험",
        "subtitle": "전 공종 필수 수칙 · 중대재해 예방",
        "accent": "#dc2626",
        "bg": "#fef2f2",
        "part_ids": ["01", "02"],
    },
    {
        "title": "2. 핵심 설비 공정",
        "subtitle": "기계 · 전기 · 소방 · 건축",
        "accent": "#2563eb",
        "bg": "#eff6ff",
        "part_ids": ["03", "04", "05", "06"],
    },
    {
        "title": "3. 시설 · 환경 인프라",
        "subtitle": "급배수 · 승강기 · 미화 · 조경 · 주차 · 보안 · 통신",
        "accent": "#059669",
        "bg": "#ecfdf5",
        "part_ids": ["07", "08", "09", "10", "11", "12", "13"],
    },
    {
        "title": "4. 비상대응 · 법정관리",
        "subtitle": "4분 골든타임 · 법정 점검 및 행정",
        "accent": "#7c3aed",
        "bg": "#f5f3ff",
        "part_ids": ["14", "15"],
    },
]

NAV_ITEMS = [
    {"id": "home", "short": "🏠 홈", "full": "🏠 전체 공종 마스터"},
    {"id": "pocketbook", "short": "📘 포켓북", "full": "📘 안전수칙 포켓북"},
    {"id": "emergency", "short": "🚨 비상대응", "full": "🚨 비상대응 골든타임"},
    {"id": "risk", "short": "⚠️ 위험도", "full": "⚠️ 위험도 등급 가이드"},
    {"id": "downloads", "short": "📥 PDF/사양", "full": "📥 다운로드 · 제작사양"},
]
NAV_IDS = [n["id"] for n in NAV_ITEMS]
NAV_FULL_BY_ID = {n["id"]: n["full"] for n in NAV_ITEMS}


# ---------------------------------------------------------------------------
# Data Loaders (Cached)
# ---------------------------------------------------------------------------
@st.cache_data
def load_handbook_data():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_binary_file(path_str: str) -> bytes:
    p = Path(path_str)
    if p.exists():
        return p.read_bytes()
    return b""


@st.cache_data
def load_image_b64(path_str: str) -> str:
    raw = load_binary_file(path_str)
    return base64.b64encode(raw).decode("ascii") if raw else ""


# ---------------------------------------------------------------------------
# Page Config & Custom CSS
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="보는 안전, 지키는 안전 : 세이프티 포켓북",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
  /* Base typography & spacing */
  .block-container {
    padding-top: 0.85rem;
    padding-bottom: 2.2rem;
    max-width: 1120px;
  }
  .hero-banner, .kpi-strip, .group-header,
  .pocket-card-header, .pocket-summary-box, .rule-box,
  .mini-card-title, .mini-card-sum, .risk-guide-card,
  .spec-item, .emergency-banner, .risk-inline-box {
    word-break: keep-all;
    overflow-wrap: break-word;
  }

  /* Slim Hero Banner */
  .hero-banner {
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 60%, #1d4ed8 100%);
    color: #ffffff;
    border-radius: 14px;
    padding: 1.05rem 1.35rem;
    margin-bottom: 0.75rem;
    box-shadow: 0 6px 18px rgba(15, 23, 42, 0.13);
    border: 1px solid rgba(255, 255, 255, 0.12);
  }
  .hero-top-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.45rem;
    margin-bottom: 0.5rem;
  }
  .hero-ci-pill {
    background: #ffffff;
    padding: 0.24rem 0.6rem;
    border-radius: 7px;
    display: inline-flex;
    align-items: center;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.12);
  }
  .hero-ci-pill img {
    height: 18px;
    width: auto;
    display: block;
  }
  .hero-version-pill {
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.25);
    color: #e0f2fe;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 0.18rem 0.58rem;
    border-radius: 999px;
  }
  .hero-title-row {
    display: flex;
    align-items: baseline;
    flex-wrap: wrap;
    gap: 0.35rem 0.6rem;
    margin-bottom: 0.45rem;
  }
  .hero-kicker {
    font-size: 0.85rem;
    font-weight: 600;
    color: #93c5fd;
  }
  .hero-title {
    font-size: 1.55rem;
    font-weight: 900;
    letter-spacing: -0.02em;
    line-height: 1.2;
    margin: 0;
    color: #ffffff;
  }
  .hero-slogan {
    display: inline-block;
    background: rgba(15, 23, 42, 0.42);
    border: 1px solid rgba(147, 197, 253, 0.3);
    border-radius: 8px;
    padding: 0.38rem 0.78rem;
    color: #f8fafc;
    line-height: 1.4;
  }
  .hero-slogan-main {
    font-size: 0.84rem;
    font-weight: 800;
    color: #ffffff;
  }
  .hero-slogan-sub {
    font-size: 0.73rem;
    font-weight: 500;
    color: #cbd5e1;
    margin-top: 0.12rem;
  }

  /* Ultra-Slim 4-Column KPI Strip (Always 4 cols even on mobile!) */
  .kpi-strip {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.45rem;
    margin-bottom: 0.85rem;
  }
  .kpi-chip {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 0.52rem 0.6rem;
    text-align: center;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
  }
  .kpi-chip-val {
    font-size: 1.08rem;
    font-weight: 900;
    line-height: 1.15;
  }
  .kpi-chip-lbl {
    font-size: 0.7rem;
    font-weight: 700;
    color: #64748b;
    margin-top: 0.1rem;
    white-space: nowrap;
  }

  /* Group Header */
  .group-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.2rem 0.6rem;
    padding: 0.5rem 0.8rem;
    border-radius: 9px;
    margin: 0.75rem 0 0.45rem 0;
    border-left: 4px solid #2563eb;
  }
  .group-title {
    font-size: 0.94rem;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.25;
  }
  .group-sub {
    font-size: 0.75rem;
    color: #475569;
    line-height: 1.3;
  }

  /* Make Home Part Buttons look like crisp left-aligned clickable cards */
  div[data-testid="stButton"] > button {
    border-radius: 10px;
    transition: all 0.15s ease;
  }

  /* Emergency Banner */
  .emergency-banner {
    background: linear-gradient(135deg, #991b1b 0%, #dc2626 100%);
    color: #ffffff;
    border-radius: 12px;
    padding: 0.95rem 1.15rem;
    margin-bottom: 0.75rem;
  }
  .emergency-kicker {
    font-size: 0.72rem;
    font-weight: 700;
    color: #fecaca;
    letter-spacing: 0.03em;
  }
  .emergency-title {
    margin: 0.12rem 0 0.2rem 0;
    color: #ffffff;
    font-size: 1.28rem;
    font-weight: 900;
    line-height: 1.25;
  }
  .emergency-desc {
    font-size: 0.82rem;
    color: #fee2e2;
    line-height: 1.4;
  }

  /* Pocketbook Detail Card */
  .pocket-card-header {
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
    color: #ffffff;
    border-radius: 13px 13px 0 0;
    padding: 0.85rem 1.1rem;
    border-bottom: 3px solid #2563eb;
  }
  .pocket-meta-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.35rem;
    margin-bottom: 0.38rem;
  }
  .card-id-pill {
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.28);
    color: #ffffff;
    font-size: 0.74rem;
    font-weight: 800;
    padding: 0.14rem 0.54rem;
    border-radius: 6px;
    letter-spacing: 0.03em;
    white-space: nowrap;
  }
  .pocket-part-label {
    font-size: 0.78rem;
    color: #cbd5e1;
    font-weight: 700;
  }
  .risk-pill {
    color: #ffffff;
    font-size: 0.7rem;
    font-weight: 800;
    padding: 0.15rem 0.58rem;
    border-radius: 999px;
    letter-spacing: 0.03em;
    text-transform: uppercase;
    white-space: nowrap;
  }
  .pocket-title-ko {
    font-size: 1.24rem;
    font-weight: 900;
    color: #ffffff;
    margin: 0;
    line-height: 1.28;
  }
  .pocket-title-en {
    font-size: 0.82rem;
    font-weight: 600;
    color: #93c5fd;
    margin-top: 0.1rem;
    line-height: 1.3;
  }
  .pocket-summary-box {
    background: #eff6ff;
    border-left: 4px solid #2563eb;
    border-radius: 8px;
    padding: 0.65rem 0.85rem;
    margin-bottom: 0.65rem;
  }
  .pocket-summary-ko {
    font-size: 0.94rem;
    font-weight: 800;
    color: #1e3a8a;
    line-height: 1.36;
  }
  .pocket-summary-en {
    font-size: 0.78rem;
    font-weight: 600;
    color: #475569;
    margin-top: 0.12rem;
    line-height: 1.34;
  }
  .risk-inline-box {
    border-radius: 9px;
    padding: 0.6rem 0.78rem;
    margin-top: 0.6rem;
  }
  .risk-inline-title {
    font-size: 0.75rem;
    font-weight: 800;
    margin-bottom: 0.15rem;
  }
  .risk-inline-desc {
    font-size: 0.79rem;
    color: #1e293b;
    line-height: 1.42;
  }

  /* Rule Item */
  .rule-box {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 0.62rem 0.8rem;
    margin-bottom: 0.45rem;
    display: flex;
    gap: 0.6rem;
    align-items: flex-start;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
  }
  .rule-num {
    background: #1e3a8a;
    color: #ffffff;
    font-size: 0.72rem;
    font-weight: 800;
    min-width: 22px;
    height: 22px;
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    margin-top: 2px;
    flex-shrink: 0;
  }
  .rule-ko {
    font-size: 0.92rem;
    font-weight: 700;
    color: #0f172a;
    line-height: 1.45;
  }
  .rule-en {
    font-size: 0.77rem;
    color: #64748b;
    margin-top: 0.14rem;
    line-height: 1.35;
  }

  /* Compact List Card */
  .mini-card-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.35rem;
    margin-bottom: 0.28rem;
  }
  .mini-card-id {
    font-size: 0.72rem;
    font-weight: 800;
    color: #1e3a8a;
    background: #eff6ff;
    padding: 0.1rem 0.42rem;
    border-radius: 5px;
  }
  .mini-card-title {
    font-size: 0.9rem;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.32;
    margin-bottom: 0.16rem;
  }
  .mini-card-sum {
    font-size: 0.76rem;
    color: #64748b;
    line-height: 1.35;
    margin-bottom: 0.38rem;
  }

  /* Risk Guide Cards */
  .risk-guide-card {
    border-radius: 12px;
    padding: 0.95rem 1.05rem;
    margin-bottom: 0.7rem;
    border: 1.5px solid #e2e8f0;
  }
  .risk-guide-action {
    background: rgba(255, 255, 255, 0.9);
    border-radius: 8px;
    padding: 0.58rem 0.78rem;
    margin-top: 0.55rem;
    font-size: 0.85rem;
    font-weight: 700;
    color: #0f172a;
    line-height: 1.42;
  }

  /* Spec Box */
  .spec-item {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-left: 4px solid #2563eb;
    border-radius: 10px;
    padding: 0.72rem 0.9rem;
    margin-bottom: 0.5rem;
  }
  .spec-item strong {
    color: #0f172a;
    font-size: 0.9rem;
  }
  .spec-item div {
    color: #475569;
    font-size: 0.8rem;
    margin-top: 0.12rem;
    line-height: 1.38;
  }

  /* Footer */
  .app-footer {
    margin-top: 1.5rem;
    padding-top: 0.85rem;
    border-top: 1px solid #e2e8f0;
    text-align: center;
    color: #64748b;
    font-size: 0.75rem;
    line-height: 1.45;
  }

  /* Mobile-First Optimization (<= 768px) */
  @media (max-width: 768px) {
    .block-container {
      padding-top: 0.45rem !important;
      padding-left: 0.65rem !important;
      padding-right: 0.65rem !important;
      padding-bottom: 1.6rem !important;
    }
    h2 {
      font-size: 1.2rem !important;
      line-height: 1.28 !important;
    }
    h3 {
      font-size: 1.02rem !important;
      line-height: 1.28 !important;
    }
    /* Cap illustration height on phones so image + summary + rule 1 stay together */
    div[data-testid="stImage"] img {
      max-height: 290px !important;
      object-fit: contain !important;
      margin: 0 auto !important;
      border-radius: 8px;
    }
    .hero-banner {
      padding: 0.78rem 0.9rem;
      border-radius: 11px;
      margin-bottom: 0.55rem;
    }
    .hero-top-row {
      margin-bottom: 0.35rem;
    }
    .hero-ci-pill {
      padding: 0.18rem 0.48rem;
    }
    .hero-ci-pill img {
      height: 15px;
    }
    .hero-version-pill {
      font-size: 0.65rem;
      padding: 0.14rem 0.45rem;
    }
    .hero-kicker {
      font-size: 0.76rem;
    }
    .hero-title {
      font-size: 1.25rem;
    }
    .hero-slogan {
      padding: 0.32rem 0.6rem;
      display: block;
    }
    .hero-slogan-main {
      font-size: 0.78rem;
    }
    .hero-slogan-sub {
      font-size: 0.67rem;
    }
    .kpi-strip {
      gap: 0.35rem;
      margin-bottom: 0.65rem;
    }
    .kpi-chip {
      padding: 0.4rem 0.25rem;
      border-radius: 8px;
    }
    .kpi-chip-val {
      font-size: 0.95rem;
    }
    .kpi-chip-lbl {
      font-size: 0.63rem;
    }
    .group-header {
      padding: 0.45rem 0.68rem;
      margin: 0.6rem 0 0.35rem 0;
      flex-direction: column;
      align-items: flex-start;
    }
    .group-title {
      font-size: 0.88rem;
    }
    .group-sub {
      font-size: 0.71rem;
    }
    .pocket-card-header {
      padding: 0.72rem 0.85rem;
      border-radius: 11px 11px 0 0;
    }
    .card-id-pill {
      font-size: 0.68rem;
      padding: 0.11rem 0.45rem;
    }
    .pocket-part-label {
      font-size: 0.71rem;
    }
    .risk-pill {
      font-size: 0.64rem;
      padding: 0.12rem 0.48rem;
    }
    .pocket-title-ko {
      font-size: 1.08rem;
    }
    .pocket-title-en {
      font-size: 0.74rem;
    }
    .pocket-summary-box {
      padding: 0.55rem 0.72rem;
      margin-bottom: 0.52rem;
    }
    .pocket-summary-ko {
      font-size: 0.87rem;
    }
    .pocket-summary-en {
      font-size: 0.73rem;
    }
    .rule-box {
      padding: 0.54rem 0.66rem;
      gap: 0.48rem;
      margin-bottom: 0.38rem;
    }
    .rule-num {
      min-width: 20px;
      height: 20px;
      font-size: 0.68rem;
    }
    .rule-ko {
      font-size: 0.86rem;
      line-height: 1.43;
    }
    .rule-en {
      font-size: 0.72rem;
    }
    .risk-inline-box {
      padding: 0.52rem 0.68rem;
    }
    .risk-inline-title {
      font-size: 0.71rem;
    }
    .risk-inline-desc {
      font-size: 0.74rem;
    }
    .emergency-banner {
      padding: 0.8rem 0.9rem;
      border-radius: 11px;
      margin-bottom: 0.6rem;
    }
    .emergency-title {
      font-size: 1.1rem;
    }
    .emergency-desc {
      font-size: 0.76rem;
    }
    .risk-guide-card {
      padding: 0.8rem 0.88rem;
    }
    .risk-guide-action {
      font-size: 0.8rem;
      padding: 0.52rem 0.68rem;
    }
  }
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# State Initialization & URL Query Params Support (?card=01-01 or ?part=14)
# ---------------------------------------------------------------------------
data = load_handbook_data()
META = data["meta"]
PARTS = data["parts"]
ITEMS = data["items"]
PARTS_BY_ID = {p["id"]: p for p in PARTS}
ITEMS_BY_ID = {it["id"]: it for it in ITEMS}


def init_state():
    if "initialized" in st.session_state:
        return
    st.session_state.initialized = True
    st.session_state.nav_id = "home"
    st.session_state.selected_part = "ALL"
    st.session_state.selected_risks = []
    st.session_state.search_query = ""
    st.session_state.view_mode = "슬라이드 상세 보기"
    st.session_state.selected_card_id = ITEMS[0]["id"]
    st.session_state.tbm_mode = False

    # Deep-link support via URL query params (great for field QR codes!)
    qp = st.query_params
    if "card" in qp and qp["card"] in ITEMS_BY_ID:
        cid = qp["card"]
        st.session_state.nav_id = "pocketbook"
        st.session_state.selected_part = ITEMS_BY_ID[cid]["partId"]
        st.session_state.selected_card_id = cid
        st.session_state.view_mode = "슬라이드 상세 보기"
    elif "part" in qp and qp["part"] in PARTS_BY_ID:
        pid = qp["part"]
        st.session_state.nav_id = "pocketbook"
        st.session_state.selected_part = pid
        first_in_part = next((x["id"] for x in ITEMS if x["partId"] == pid), ITEMS[0]["id"])
        st.session_state.selected_card_id = first_in_part
        st.session_state.view_mode = "슬라이드 상세 보기"


init_state()


def go_to_part(part_id: str, view_mode: str = "슬라이드 상세 보기"):
    st.session_state.nav_id = "pocketbook"
    st.session_state.selected_part = part_id
    st.session_state.selected_risks = []
    st.session_state.search_query = ""
    st.session_state.view_mode = view_mode
    if part_id != "ALL":
        first_in_part = next((x["id"] for x in ITEMS if x["partId"] == part_id), ITEMS[0]["id"])
        st.session_state.selected_card_id = first_in_part


def go_to_card(card_id: str):
    if card_id in ITEMS_BY_ID:
        st.session_state.nav_id = "pocketbook"
        st.session_state.selected_card_id = card_id
        st.session_state.view_mode = "슬라이드 상세 보기"
        try:
            st.query_params["card"] = card_id
        except Exception:
            pass


# ---------------------------------------------------------------------------
# Sidebar (Optional Drawer for Desktop / Quick PDF)
# ---------------------------------------------------------------------------
with st.sidebar:
    ci_b64 = load_image_b64(str(CI_LOGO_PATH))
    if ci_b64:
        st.markdown(
            f'<div style="background:#ffffff; padding:0.45rem 0.7rem; border-radius:10px; '
            f'border:1px solid #e2e8f0; margin-bottom:0.75rem; text-align:center;">'
            f'<img src="data:image/png;base64,{ci_b64}" style="max-height:24px; width:auto;" />'
            f"</div>",
            unsafe_allow_html=True,
        )

    st.markdown("### 🛡️ 세이프티 포켓북")
    st.caption(f"{META['tower']} · {META['total_parts']}개 공종 · {META['total_items']}개 수칙")

    side_choice = st.radio(
        "메뉴 이동",
        NAV_IDS,
        index=NAV_IDS.index(st.session_state.nav_id),
        format_func=lambda nid: NAV_FULL_BY_ID[nid],
        label_visibility="collapsed",
    )
    if side_choice != st.session_state.nav_id:
        st.session_state.nav_id = side_choice
        st.rerun()

    st.divider()
    pdf_bytes = load_binary_file(str(PDF_PATH))
    if pdf_bytes:
        st.download_button(
            label="📥 포켓북 PDF 다운로드 (136p)",
            data=pdf_bytes,
            file_name="세이프티포켓북_B7_최종본_136p.pdf",
            mime="application/pdf",
            width="stretch",
        )
    st.caption(f"버전: {META['version']} · 제작: {META['creator']}")


# ---------------------------------------------------------------------------
# Top 1-Tap Mobile & Desktop Navigation Bar (No Sidebar Hunting!)
# ---------------------------------------------------------------------------
with st.container(horizontal=True, gap="small"):
    for nav_item in NAV_ITEMS:
        is_active = st.session_state.nav_id == nav_item["id"]
        if st.button(
            nav_item["short"],
            key=f"topnav_{nav_item['id']}",
            type="primary" if is_active else "secondary",
        ):
            if not is_active:
                st.session_state.nav_id = nav_item["id"]
                st.rerun()


# ---------------------------------------------------------------------------
# Reusable Render Helpers
# ---------------------------------------------------------------------------
def render_hero():
    ci_b64_local = load_image_b64(str(CI_LOGO_PATH))
    ci_html = (
        f'<div class="hero-ci-pill"><img src="data:image/png;base64,{ci_b64_local}" alt="POSCO International" /></div>'
        if ci_b64_local
        else ""
    )
    slogan_raw = META["slogan"]
    if "'26년" in slogan_raw:
        s_main, s_sub = slogan_raw.split("'26년", 1)
        slogan_html = (
            f'<div class="hero-slogan-main">🛡️ {html.escape(s_main.strip())}</div>'
            f'<div class="hero-slogan-sub">\'26년{html.escape(s_sub)}</div>'
        )
    else:
        slogan_html = f'<div class="hero-slogan-main">🛡️ {html.escape(slogan_raw)}</div>'

    st.markdown(
        f"""
        <div class="hero-banner">
          <div class="hero-top-row">
            {ci_html}
            <span class="hero-version-pill">15공종 · 120수칙 · B7 최종본</span>
          </div>
          <div class="hero-title-row">
            <span class="hero-kicker">보는 안전, 지키는 안전 :</span>
            <h1 class="hero-title">세이프티 포켓북</h1>
          </div>
          <div class="hero-slogan">{slogan_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_prev_next_bar(filtered_ids: list, curr_idx: int, pos_key: str):
    """Always-horizontal Prev / Counter / Next bar (stays 1 row on mobile!)."""
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        if st.button(
            "◀ 이전",
            disabled=(curr_idx == 0),
            key=f"prev_card_{pos_key}",
        ):
            st.session_state.selected_card_id = filtered_ids[curr_idx - 1]
            st.rerun()
        st.caption(f"**{curr_idx + 1} / {len(filtered_ids)}**  (`{filtered_ids[curr_idx]}`)")
        if st.button(
            "다음 ▶",
            disabled=(curr_idx == len(filtered_ids) - 1),
            type="primary",
            key=f"next_card_{pos_key}",
        ):
            st.session_state.selected_card_id = filtered_ids[curr_idx + 1]
            st.rerun()


def render_card_detail(card: dict, show_tbm_toggle: bool = True, key_prefix: str = "detail"):
    part = PARTS_BY_ID.get(card["partId"], {"name": "", "icon": "📘"})
    rmeta = RISK_META.get(card["risk"], RISK_META["Medium"])
    img_path = IMAGES_DIR / f"{card['id']}.jpg"

    # Card Top Header Bar
    st.markdown(
        f"""
        <div class="pocket-card-header">
          <div class="pocket-meta-row">
            <div style="display:flex; align-items:center; gap:0.4rem; flex-wrap:wrap;">
              <span class="card-id-pill">No. {html.escape(card['id'])}</span>
              <span class="pocket-part-label">
                {part['icon']} Part {html.escape(card['partId'])}. {html.escape(part['name'])}
              </span>
            </div>
            <span class="risk-pill" style="background:{rmeta['color']};">{rmeta['badge']} · {rmeta['label_ko']}</span>
          </div>
          <div class="pocket-title-ko">{html.escape(card['title_ko'])}</div>
          <div class="pocket-title-en">{html.escape(card['title_en'])}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        col_img, col_txt = st.columns([4, 6], gap="medium")

        with col_img:
            if img_path.exists():
                st.image(str(img_path), width="stretch")
            else:
                st.warning(f"이미지를 찾을 수 없습니다: {img_path.name}")

        with col_txt:
            st.markdown(
                f"""
                <div class="pocket-summary-box">
                  <div class="pocket-summary-ko">📌 {html.escape(card['summary_ko'])}</div>
                  <div class="pocket-summary-en">{html.escape(card['summary_en'])}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            tbm_active = False
            if show_tbm_toggle:
                tbm_active = st.toggle(
                    "✅ 현장 TBM 체크리스트 모드",
                    value=st.session_state.tbm_mode,
                    key=f"{key_prefix}_tbm_toggle_{card['id']}",
                )
                st.session_state.tbm_mode = tbm_active

            if tbm_active:
                checked_count = 0
                total_rules = len(card["rules"])
                for idx, rule in enumerate(card["rules"], start=1):
                    chk = st.checkbox(
                        f"**{idx}. {rule['ko']}**",
                        key=f"{key_prefix}_chk_{card['id']}_{idx}",
                    )
                    if rule["en"]:
                        st.caption(f"　　{rule['en']}")
                    if chk:
                        checked_count += 1
                st.progress(checked_count / max(total_rules, 1))
                if checked_count == total_rules:
                    st.success(f"🎉 TBM 핵심 안전수칙 {total_rules}/{total_rules}개 확인 완료!")
                else:
                    st.info(f"점검 진행률: {checked_count} / {total_rules} 항목 확인")
            else:
                for idx, rule in enumerate(card["rules"], start=1):
                    en_html = (
                        f'<div class="rule-en">{html.escape(rule["en"])}</div>'
                        if rule["en"]
                        else ""
                    )
                    st.markdown(
                        f"""
                        <div class="rule-box">
                          <span class="rule-num">{idx}</span>
                          <div>
                            <div class="rule-ko">{html.escape(rule['ko'])}</div>
                            {en_html}
                          </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            # Action guide neatly after rules so mobile flow stays Illustration -> Summary -> Rules -> Action
            st.markdown(
                f"""
                <div class="risk-inline-box" style="background:{rmeta['bg']}; border:1px solid {rmeta['border']};">
                  <div class="risk-inline-title" style="color:{rmeta['color']};">
                    ⚠️ {rmeta['badge']} ({rmeta['label_ko']}) 행동요령
                  </div>
                  <div class="risk-inline-desc">
                    {html.escape(rmeta['action'])}
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def filter_items(part_id: str, risks: list, query: str) -> list:
    q = (query or "").strip().lower()
    result = []
    for it in ITEMS:
        if part_id != "ALL" and it["partId"] != part_id:
            continue
        if risks and it["risk"] not in risks:
            continue
        if q:
            part_name = PARTS_BY_ID.get(it["partId"], {}).get("name", "")
            haystack = " ".join(
                [
                    it["id"],
                    part_name,
                    it["title_ko"],
                    it["title_en"],
                    it["summary_ko"],
                    it["summary_en"],
                    " ".join(r["ko"] + " " + r["en"] for r in it["rules"]),
                ]
            ).lower()
            if q not in haystack:
                continue
        result.append(it)
    return result


# ---------------------------------------------------------------------------
# VIEW 1: 전체 공종 마스터 (Home — Slim & Single-Tap Part Cards)
# ---------------------------------------------------------------------------
if st.session_state.nav_id == "home":
    render_hero()

    # Inline Quick Search (no heavy box padding)
    home_q = st.text_input(
        "🔍 빠른 안전수칙 검색",
        placeholder="🔍 키워드 검색 (예: 밀폐공간, LOTO, 사다리, 화기, CPR, 02-01...)",
        key="home_quick_search",
        label_visibility="collapsed",
    )

    if home_q.strip():
        quick_hits = filter_items("ALL", [], home_q)
        st.caption(f"검색 결과 **{len(quick_hits)}건** (터치하면 해당 카드로 바로 이동)")
        if quick_hits:
            with st.container(horizontal=True, gap="small"):
                for hit in quick_hits[:8]:
                    rm = RISK_META.get(hit["risk"], RISK_META["Medium"])
                    if st.button(
                        f"[{hit['id']}] {hit['title_ko']} · {rm['label_ko']}",
                        key=f"qhit_{hit['id']}",
                    ):
                        go_to_card(hit["id"])
                        st.rerun()
                if len(quick_hits) > 8:
                    if st.button(f"전체 {len(quick_hits)}건 보기 →", type="primary", key="qhit_all"):
                        st.session_state.nav_id = "pocketbook"
                        st.session_state.selected_part = "ALL"
                        st.session_state.search_query = home_q
                        st.session_state.view_mode = "카드 목록 보기"
                        st.rerun()

    # Ultra-Slim 4-Column KPI Strip (single compact row on phones too!)
    crit_cnt = sum(1 for x in ITEMS if x["risk"] == "Critical")
    high_cnt = sum(1 for x in ITEMS if x["risk"] == "High")
    med_low_cnt = len(ITEMS) - crit_cnt - high_cnt

    st.markdown(
        f"""
        <div class="kpi-strip">
          <div class="kpi-chip">
            <div class="kpi-chip-val" style="color:#1e3a8a;">15개</div>
            <div class="kpi-chip-lbl">전체 공종</div>
          </div>
          <div class="kpi-chip">
            <div class="kpi-chip-val" style="color:#2563eb;">120종</div>
            <div class="kpi-chip-lbl">안전수칙</div>
          </div>
          <div class="kpi-chip">
            <div class="kpi-chip-val" style="color:#dc2626;">{crit_cnt + high_cnt}건</div>
            <div class="kpi-chip-lbl">치명·고위험</div>
          </div>
          <div class="kpi-chip">
            <div class="kpi-chip-val" style="color:#059669;">{med_low_cnt}건</div>
            <div class="kpi-chip-lbl">일반·예방</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Single-Tap Unified Part Buttons (No split unclickable box + button!)
    for grp in PART_GROUPS:
        st.markdown(
            f"""
            <div class="group-header" style="background:{grp['bg']}; border-left-color:{grp['accent']};">
              <div class="group-title">{grp['title']}</div>
              <div class="group-sub">{grp['subtitle']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        grp_parts = [PARTS_BY_ID[pid] for pid in grp["part_ids"] if pid in PARTS_BY_ID]
        cols_per_row = 4 if len(grp_parts) >= 4 else len(grp_parts)
        for row_start in range(0, len(grp_parts), cols_per_row):
            row_slice = grp_parts[row_start : row_start + cols_per_row]
            cols = st.columns(cols_per_row, gap="small")
            for c_idx, part in enumerate(row_slice):
                end_str = str(part["count"]).zfill(2)
                btn_label = f"{part['icon']} **Part {part['id']} · {part['name']}**  \n`{part['id']}-01~{end_str}` · {part['count']}종"
                with cols[c_idx]:
                    if st.button(
                        btn_label,
                        key=f"open_part_{part['id']}",
                        help=part["desc"],
                        width="stretch",
                    ):
                        go_to_part(part["id"], "슬라이드 상세 보기")
                        st.rerun()


# ---------------------------------------------------------------------------
# VIEW 2: 안전수칙 포켓북 (Collapsible Filter + Instant Card + Top/Bottom Nav)
# ---------------------------------------------------------------------------
elif st.session_state.nav_id == "pocketbook":
    part_options = ["ALL"] + [p["id"] for p in PARTS]

    def format_part_opt(pid):
        if pid == "ALL":
            return "📚 전체 공종 마스터 (120종)"
        p = PARTS_BY_ID[pid]
        return f"{p['icon']} Part {p['id']}. {p['name']} ({p['count']})"

    # Active Filter Summary for Expander Header
    active_part_label = (
        "전체 공종"
        if st.session_state.selected_part == "ALL"
        else f"Part {st.session_state.selected_part}. {PARTS_BY_ID[st.session_state.selected_part]['name']}"
    )
    active_tags = [active_part_label]
    if st.session_state.selected_risks:
        active_tags.append("위험도:" + "/".join(st.session_state.selected_risks))
    if st.session_state.search_query.strip():
        active_tags.append(f"검색:'{st.session_state.search_query.strip()}'")

    # Collapsible Filter Drawer -> Cards appear immediately on mobile first screen!
    with st.expander(f"🔍 공종 · 위험도 · 키워드 필터  ({ ' · '.join(active_tags) })", expanded=False):
        f1, f2 = st.columns(2)
        with f1:
            selected_part = st.selectbox(
                "공종 파트 선택",
                part_options,
                index=part_options.index(st.session_state.selected_part),
                format_func=format_part_opt,
            )
            st.session_state.selected_part = selected_part

        with f2:
            selected_risks = st.multiselect(
                "위험도 필터",
                ["Critical", "High", "Medium", "Low"],
                default=st.session_state.selected_risks,
                format_func=lambda r: f"{r} ({RISK_META[r]['label_ko']})",
                placeholder="전체 위험도",
            )
            st.session_state.selected_risks = selected_risks

        f3, f4 = st.columns([2, 1.4])
        with f3:
            search_q = st.text_input(
                "키워드 검색",
                value=st.session_state.search_query,
                placeholder="밀폐공간, LOTO, CPR, 02-01...",
            )
            st.session_state.search_query = search_q
        with f4:
            view_mode = st.radio(
                "보기 방식",
                ["슬라이드 상세 보기", "카드 목록 보기"],
                index=0 if st.session_state.view_mode == "슬라이드 상세 보기" else 1,
                horizontal=True,
            )
            st.session_state.view_mode = view_mode

    filtered = filter_items(
        st.session_state.selected_part,
        st.session_state.selected_risks,
        st.session_state.search_query,
    )

    if not filtered:
        st.warning("검색 조건에 해당하는 안전수칙 카드가 없습니다. 필터를 초기화해 주세요.")
        if st.button("필터 초기화", type="primary"):
            st.session_state.selected_part = "ALL"
            st.session_state.selected_risks = []
            st.session_state.search_query = ""
            st.rerun()
    else:
        # Compact View Switch Bar (1 line!)
        with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
            st.caption(f"📘 **{active_part_label}** · 총 **{len(filtered)}개** 수칙")
            toggle_label = "📑 목록 보기" if st.session_state.view_mode == "슬라이드 상세 보기" else "📖 상세 보기"
            if st.button(toggle_label, key="quick_view_switch"):
                st.session_state.view_mode = (
                    "카드 목록 보기"
                    if st.session_state.view_mode == "슬라이드 상세 보기"
                    else "슬라이드 상세 보기"
                )
                st.rerun()

        if st.session_state.view_mode == "슬라이드 상세 보기":
            filtered_ids = [x["id"] for x in filtered]
            if st.session_state.selected_card_id not in filtered_ids:
                st.session_state.selected_card_id = filtered_ids[0]
            curr_idx = filtered_ids.index(st.session_state.selected_card_id)

            # Quick Card Dropdown + Top Prev/Next Bar
            chosen_id = st.selectbox(
                "카드 바로 선택",
                filtered_ids,
                index=curr_idx,
                format_func=lambda cid: f"[{cid}] {ITEMS_BY_ID[cid]['title_ko']} ({RISK_META[ITEMS_BY_ID[cid]['risk']]['label_ko']})",
                label_visibility="collapsed",
            )
            if chosen_id != st.session_state.selected_card_id:
                st.session_state.selected_card_id = chosen_id
                st.rerun()

            render_prev_next_bar(filtered_ids, curr_idx, pos_key="top")
            render_card_detail(filtered[curr_idx], show_tbm_toggle=True, key_prefix="reader")
            # Bottom Prev/Next Bar -> Thumb navigation right after reading rules!
            render_prev_next_bar(filtered_ids, curr_idx, pos_key="bottom")

        else:
            # Paginated Card Grid View (12 cards per page)
            page_size = 12
            total_pages = max(1, (len(filtered) + page_size - 1) // page_size)
            if total_pages > 1:
                curr_page = st.slider(
                    f"페이지 이동 (총 {total_pages}페이지)",
                    min_value=1,
                    max_value=total_pages,
                    value=1,
                    key="grid_page_slider",
                )
            else:
                curr_page = 1

            start_i = (curr_page - 1) * page_size
            page_slice = filtered[start_i : start_i + page_size]

            cols_per_row = 3
            for r_start in range(0, len(page_slice), cols_per_row):
                row_items = page_slice[r_start : r_start + cols_per_row]
                cols = st.columns(cols_per_row)
                for idx, item in enumerate(row_items):
                    rm = RISK_META.get(item["risk"], RISK_META["Medium"])
                    img_p = IMAGES_DIR / f"{item['id']}.jpg"
                    with cols[idx]:
                        with st.container(border=True):
                            st.markdown(
                                f"""
                                <div class="mini-card-meta">
                                  <span class="mini-card-id">No. {html.escape(item['id'])}</span>
                                  <span class="risk-pill" style="background:{rm['color']}; font-size:0.66rem; padding:0.1rem 0.45rem;">
                                    {rm['badge']}
                                  </span>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )
                            if img_p.exists():
                                st.image(str(img_p), width="stretch")
                            st.markdown(
                                f"""
                                <div class="mini-card-title">{html.escape(item['title_ko'])}</div>
                                <div class="mini-card-sum">{html.escape(item['summary_ko'])}</div>
                                """,
                                unsafe_allow_html=True,
                            )
                            if st.button(
                                "📖 상세 수칙 보기",
                                key=f"grid_open_{item['id']}",
                                width="stretch",
                            ):
                                go_to_card(item["id"])
                                st.rerun()


# ---------------------------------------------------------------------------
# VIEW 3: 비상대응 골든타임 (Part 14 Instant Access)
# ---------------------------------------------------------------------------
elif st.session_state.nav_id == "emergency":
    st.markdown(
        """
        <div class="emergency-banner">
          <div class="emergency-kicker">EMERGENCY GOLDEN TIME · PART 14</div>
          <div class="emergency-title">🚨 비상 대응 / 4분 골든타임</div>
          <div class="emergency-desc">
            사고 발생 즉시 상황을 터치해 응급처치 절차를 확인하세요. (긴급신고 119 / 방재실 통보)
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    em_items = [x for x in ITEMS if x["partId"] == "14"]
    em_ids = [x["id"] for x in em_items]
    if "em_selected_id" not in st.session_state or st.session_state.em_selected_id not in em_ids:
        st.session_state.em_selected_id = em_ids[0]

    with st.container(horizontal=True, gap="small"):
        for em in em_items:
            is_sel = st.session_state.em_selected_id == em["id"]
            if st.button(
                f"{em['id']} · {em['title_ko']}",
                key=f"em_btn_{em['id']}",
                type="primary" if is_sel else "secondary",
            ):
                st.session_state.em_selected_id = em["id"]
                st.rerun()

    selected_em = ITEMS_BY_ID[st.session_state.em_selected_id]
    render_card_detail(selected_em, show_tbm_toggle=False, key_prefix="em")


# ---------------------------------------------------------------------------
# VIEW 4: 위험도 등급 가이드 (Risk Matrix from Page 3)
# ---------------------------------------------------------------------------
elif st.session_state.nav_id == "risk":
    st.markdown("## ⚠️ 위험도 등급 기준 및 행동 요령")
    st.caption("Risk Rating Definitions & Action Guidelines — 세이프티 포켓북 3페이지 표준 기준")

    c_left, c_right = st.columns(2, gap="medium")
    risk_order = ["Critical", "High", "Medium", "Low"]

    for idx, rkey in enumerate(risk_order):
        rm = RISK_META[rkey]
        cnt = sum(1 for x in ITEMS if x["risk"] == rkey)
        target_col = c_left if idx % 2 == 0 else c_right
        with target_col:
            st.markdown(
                f"""
                <div class="risk-guide-card" style="background:{rm['bg']}; border-color:{rm['border']};">
                  <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
                    <span class="risk-pill" style="background:{rm['color']}; font-size:0.78rem; padding:0.2rem 0.68rem;">
                      {rm['badge']}
                    </span>
                    <span style="font-weight:900; font-size:0.95rem; color:{rm['color']};">{rm['label_ko']} ({cnt}종)</span>
                  </div>
                  <div style="font-size:0.88rem; color:#1e293b; font-weight:600; line-height:1.42;">
                    {html.escape(rm['desc'])}
                  </div>
                  <div class="risk-guide-action" style="border-left:4px solid {rm['color']};">
                    <div style="font-size:0.74rem; color:{rm['color']}; font-weight:800; margin-bottom:0.16rem;">필수 행동요령</div>
                    {html.escape(rm['action'])}
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(
                f"{rm['label_ko']} ({cnt}개) 카드 모아보기 →",
                key=f"risk_jump_{rkey}",
                width="stretch",
            ):
                st.session_state.nav_id = "pocketbook"
                st.session_state.selected_part = "ALL"
                st.session_state.selected_risks = [rkey]
                st.session_state.search_query = ""
                st.session_state.view_mode = "슬라이드 상세 보기"
                st.rerun()


# ---------------------------------------------------------------------------
# VIEW 5: 다운로드 · 제작사양 (Downloads & Spec Guide)
# ---------------------------------------------------------------------------
elif st.session_state.nav_id == "downloads":
    st.markdown("## 📥 자료 다운로드 및 제작 사양")

    dl_col, spec_col = st.columns([1, 1.15], gap="medium")

    with dl_col:
        with st.container(border=True):
            st.markdown("### 📄 최종본 PDF 다운로드")
            st.write(
                "표지, 전체 공종 목차, 위험도 가이드, 120개 안전수칙 카드, 인쇄 가이드, "
                "현장 메모지 11p 및 뒤표지가 포함된 **전체 136페이지 최종본**입니다."
            )
            pdf_bytes_main = load_binary_file(str(PDF_PATH))
            if pdf_bytes_main:
                size_mb = len(pdf_bytes_main) / (1024 * 1024)
                st.info(f"총 136p · B7 가로형 (125×88mm) · 모바일 최적화 ({size_mb:.1f} MB)")
                st.download_button(
                    label="📥 세이프티 포켓북 전체 PDF 다운로드 (136p)",
                    data=pdf_bytes_main,
                    file_name="세이프티포켓북_B7_최종본_136p.pdf",
                    mime="application/pdf",
                    type="primary",
                    width="stretch",
                )
            else:
                st.warning("PDF 파일이 아직 준비되지 않았습니다.")

        if BACK_COVER_PATH.exists():
            with st.container(border=True):
                st.markdown("### 🏢 뒤표지 아트워크 (Back Cover)")
                st.image(str(BACK_COVER_PATH), width="stretch")
                st.caption(f"{META['tower']} · VISUAL SAFETY · SMART POCKETBOOK · 제작 : {META['creator']}")

    with spec_col:
        with st.container(border=True):
            st.markdown("### 📐 B7 포켓북 표준 제작 및 인쇄 사양")
            specs = [
                ("1. 규격 (판형) : 125 × 88 mm", "B7 가로형 여권 규격 · 작업복 포켓 수납 최적화"),
                ("2. 총 페이지 수 : 136 페이지 (양면 68매)", "표지(1) + 목차(1) + 위험도(1) + 본문(120) + 가이드(1) + 메모(11) + 뒤표지(1)"),
                ("3. 제본 방식 : 상단 125mm 트윈 와이어 스프링", "상단 8mm 타공 · 360도 완전 회전 플립업(Flip-up)"),
                ("4. 인쇄 및 용지 사양", "양면 4도 칼라 · 표지 스노우/아트지 250~300g(무광 코팅) · 내지 백색 모조지 100~120g"),
                ("5. 현장 조작성 : 한 손 엄지 넘김 최적화", "짧은 변 넘김 양면 인쇄 · 국문 10.5pt / 영문 8pt 고시인성 활자"),
            ]
            for title, desc in specs:
                st.markdown(
                    f"""
                    <div class="spec-item">
                      <strong>{html.escape(title)}</strong>
                      <div>{html.escape(desc)}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="app-footer">
      <strong>{html.escape(META['tower'])}</strong> · 보는 안전, 지키는 안전 : 세이프티 포켓북 ({html.escape(META['version'])}) · 제작 : {html.escape(META['creator'])}
    </div>
    """,
    unsafe_allow_html=True,
)
