from __future__ import annotations
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path
import json
import textwrap
from io import BytesIO
from zoneinfo import ZoneInfo
from typing import Dict, List, Optional, Tuple
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
# ngrok http 5000
# streamlit run service_v16.py --server.address 0.0.0.0 --server.port 8081

st.set_page_config(
    page_title="通路管理系統",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "psop_service_fee.db"
UPLOAD_DIR = APP_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

CSS = """
<style>
    [data-testid="stSidebar"] {
        background: #112033;
        color: white;
        min-width: 280px;
        max-width: 280px;
    }
    [data-testid="stSidebar"] * {
        color: white;
    }
    [data-testid="stSidebar"] .stButton button {
        width: 100%;
        background: rgba(255,255,255,0.06);
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 12px;
        padding: 0.55rem 0.8rem;
        text-align: left;
        font-weight: 600;
    }
    [data-testid="stSidebar"] .stButton button:hover {
        background: rgba(255,255,255,0.14);
        border-color: rgba(255,255,255,0.20);
    }
    [data-testid="stSidebar"] details {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        margin-bottom: 0.65rem;
        padding: 0.15rem 0.45rem 0.35rem 0.45rem;
    }
    [data-testid="stSidebar"] details summary {
        background: rgba(255,255,255,0.10);
        color: white !important;
        border-radius: 12px;
        padding: 0.45rem 0.6rem;
        font-weight: 700;
    }
    .brand {
        display: flex;
        align-items: center;
        gap: 0.7rem;
        font-size: 1.15rem;
        font-weight: 800;
        margin: 0.25rem 0 1rem 0;
        color: white;
    }
    .brand-badge {
        width: 36px;
        height: 36px;
        border-radius: 999px;
        border: 2px solid rgba(255,255,255,0.85);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 1rem;
        flex: 0 0 36px;
    }
    .section-title {
        font-size: 1rem;
        font-weight: 700;
        margin: 0.8rem 0 0.3rem 0;
        opacity: 0.95;
    }
    .menu-group {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        padding: 0.2rem 0.4rem 0.4rem 0.4rem;
        margin-bottom: 0.6rem;
    }
    .page-title {
        font-size: 2rem;
        font-weight: 800;
        margin-bottom: 0.2rem;
    }
    .subtle {
        color: #64748b;
        font-size: 0.95rem;
    }
    .content-card {
        background: #ffffff;
        border-radius: 18px;
        padding: 1rem 1.1rem;
        border: 1px solid #e5e7eb;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        margin-bottom: 1rem;
    }
    .card-title {
        font-size: 1rem;
        font-weight: 800;
        margin-bottom: 0.9rem;
        color: #0f172a;
    }
    .kpi-card {
        background: white;
        border-radius: 18px;
        padding: 1rem 1rem 0.9rem 1rem;
        border: 1px solid #e5e7eb;
        min-height: 122px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    .kpi-card.total {
        border: 2px solid #6366f1;
    }
    .kpi-icon {
        font-size: 1.25rem;
        margin-bottom: 0.35rem;
    }
    .kpi-label {
        font-size: 0.82rem;
        color: #64748b;
        font-weight: 700;
    }
    .kpi-value {
        font-size: 1.85rem;
        font-weight: 800;
        color: #0f172a;
        margin-top: 0.15rem;
    }
    .kpi-sub {
        font-size: 0.76rem;
        color: #94a3b8;
        margin-top: 0.2rem;
    }

    .rank-card {
        background: white;
        border-radius: 18px;
        padding: 1rem 1.1rem;
        border: 1px solid #e5e7eb;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        margin-top: 1rem;
        height: 100%;
        min-height: 560px;
        display: flex;
        flex-direction: column;
    }
    .rank-title {
        font-size: 1rem;
        font-weight: 800;
        margin-bottom: 1rem;
        color: #0f172a;
    }
    .rank-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.95rem;
    }
    .rank-table th {
        text-align: left;
        padding: 0.75rem 0.4rem;
        color: #64748b;
        font-weight: 700;
        border-bottom: 1px solid #e5e7eb;
    }
    .rank-table td {
        padding: 0.85rem 0.4rem;
        border-bottom: 1px solid #eef2f7;
        vertical-align: middle;
    }
    .rank-pill {
        width: 26px;
        height: 26px;
        border-radius: 999px;
        background: #e0e7ff;
        color: #4f46e5;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 0.85rem;
    }
    .bar-track {
        width: 100%;
        height: 8px;
        background: #eef2ff;
        border-radius: 999px;
        overflow: hidden;
    }
    .bar-fill {
        height: 100%;
        background: linear-gradient(90deg, #6366f1 0%, #818cf8 100%);
        border-radius: 999px;
    }
    .comp-legend {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 0.55rem 0.9rem;
        margin: 0.55rem 0.25rem 0.1rem 0.25rem;
        padding-bottom: 0.1rem;
    }
    .comp-legend-item {
        display: flex;
        align-items: center;
        gap: 0.45rem;
        min-width: 0;
        font-size: 0.82rem;
        color: #334155;
        line-height: 1.15;
    }
    .comp-legend-item-main {
        display: flex;
        align-items: center;
        gap: 0.45rem;
        min-width: 0;
        flex: 1 1 auto;
    }
    .comp-pct {
        flex: 0 0 auto;
        font-weight: 700;
        font-size: 0.8rem;
        white-space: nowrap;
    }
    .comp-dot {
        width: 10px;
        height: 10px;
        border-radius: 999px;
        flex: 0 0 10px;
    }
    .comp-label {
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }

    .chart-shell {
        background: #fff;
        border: 1px solid #e5e7eb;
        border-radius: 22px;
        padding: 1rem 1rem 0.8rem 1rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        margin-bottom: 1rem;
    }

    .chart-shell-title {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        background: #fff;
        border: 1px solid #e5e7eb;
        border-radius: 18px;
        padding: 0.9rem 1rem;
        font-size: 1rem;
        font-weight: 900;
        color: #0f172a;
        margin-bottom: 0.9rem;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    }

    .chart-shell-subtitle {
        font-size: 0.82rem;
        font-weight: 600;
        color: #94a3b8;
        margin-top: 0.2rem;
    }

</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def qdf(sql: str, params: tuple = ()) -> pd.DataFrame:
    with get_conn() as conn:
        return pd.read_sql_query(sql, conn, params=params)

def exec_sql(sql: str, params: tuple = ()) -> None:
    with get_conn() as conn:
        conn.execute(sql, params)
        conn.commit()

def exec_many(sql: str, rows: List[tuple]) -> None:
    with get_conn() as conn:
        conn.executemany(sql, rows)
        conn.commit()

def table_exists(name: str) -> bool:
    return not qdf(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
        (name,),
    ).empty

def money(x) -> str:
    try:
        return f"${float(x):,.0f}"
    except Exception:
        return "$0"

def money_wan(x) -> str:
    try:
        value = float(x)
        if abs(value) < 10000:
            return f"${value:,.0f}"
        return f"${value/10000:,.1f}萬"
    except Exception:
        return "$0"

def format_money_zero(x) -> str:
    """Backward-compatible money formatter used by the lower detail section."""
    return money(x)

def weekday_zh(d: date) -> str:
    return "一二三四五六日"[d.weekday()]

DDL = """
CREATE TABLE IF NOT EXISTS parking_lot (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lot_code TEXT NOT NULL UNIQUE,
    lot_name TEXT NOT NULL,
    dealer_code TEXT,
    region TEXT,
    address TEXT,
    operator_unit TEXT,
    business_status TEXT DEFAULT '營運中',
    service_status TEXT DEFAULT '啟用',
    is_active INTEGER DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS recipient_group (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_name TEXT NOT NULL UNIQUE,
    to_emails TEXT NOT NULL,
    cc_emails TEXT,
    bcc_emails TEXT,
    notes TEXT,
    is_active INTEGER DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS mail_template (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    template_key TEXT NOT NULL UNIQUE,
    template_name TEXT NOT NULL,
    subject_tpl TEXT NOT NULL,
    body_tpl TEXT NOT NULL,
    attachment_rule TEXT,
    is_active INTEGER DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS mail_schedule (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mail_item TEXT NOT NULL,
    schedule_no TEXT NOT NULL UNIQUE,
    template_id INTEGER NOT NULL,
    group_id INTEGER NOT NULL,
    send_at TEXT NOT NULL,
    reply_deadline TEXT,
    service_effective_date TEXT,
    urgent_flag INTEGER DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'draft',
    created_by TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (template_id) REFERENCES mail_template(id),
    FOREIGN KEY (group_id) REFERENCES recipient_group(id)
);

CREATE TABLE IF NOT EXISTS mail_schedule_target (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    schedule_id INTEGER NOT NULL,
    lot_code TEXT NOT NULL,
    lot_name TEXT NOT NULL,
    dealer_code TEXT,
    region TEXT,
    business_status TEXT,
    service_status TEXT,
    sort_order INTEGER DEFAULT 0,
    is_selected INTEGER DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (schedule_id) REFERENCES mail_schedule(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS send_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    schedule_id INTEGER NOT NULL,
    action_type TEXT NOT NULL DEFAULT 'send',
    send_status TEXT NOT NULL,
    sent_at TEXT,
    error_message TEXT,
    mail_subject TEXT,
    recipients_to TEXT,
    recipients_cc TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (schedule_id) REFERENCES mail_schedule(id)
);

CREATE TABLE IF NOT EXISTS reason_param (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    action_kind TEXT NOT NULL,
    reason_text TEXT NOT NULL,
    sort_order INTEGER DEFAULT 0,
    is_active INTEGER DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS service_fee (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ym TEXT,
    parent_company_code TEXT,
    dealer_code TEXT,
    operator_name TEXT,
    etag_temp_fee REAL DEFAULT 0,
    etag_monthly_fee REAL DEFAULT 0,
    etag_prize_fee REAL DEFAULT 0,
    aps_non_cash REAL DEFAULT 0,
    aps_cash REAL DEFAULT 0,
    aps_non_agent REAL DEFAULT 0,
    utaggo_pay REAL DEFAULT 0,
    utaggo_parking REAL DEFAULT 0,
    far_easystore_prize REAL DEFAULT 0,
    charging_fee REAL DEFAULT 0,
    monthly_collection_fee REAL DEFAULT 0,
    total_service_fee REAL DEFAULT 0,
    imported_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS service_fee_import_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    row_count INTEGER NOT NULL,
    imported_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dealer_master (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dealer_code TEXT NOT NULL UNIQUE,
    dealer_name TEXT,
    founder TEXT,
    ao_rep TEXT,
    group_name TEXT,
    region TEXT,
    city TEXT,
    admin_area TEXT,
    phone TEXT,
    imported_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""

def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(DDL)

    if qdf("SELECT COUNT(*) AS n FROM recipient_group").iloc[0]["n"] == 0:
        exec_many(
            """
            INSERT INTO recipient_group (group_name, to_emails, cc_emails, bcc_emails, notes)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                ("內部通知群組", "a@example.com;b@example.com", "cc1@example.com", "", "示範"),
                ("外部通知群組", "dealer@example.com", "", "", "示範"),
            ],
        )

    if qdf("SELECT COUNT(*) AS n FROM mail_template").iloc[0]["n"] == 0:
        exec_many(
            """
            INSERT INTO mail_template (template_key, template_name, subject_tpl, body_tpl, attachment_rule)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (
                    "open_internal",
                    "停車服務開啟通知-內部",
                    "【停車服務開啟通知】{send_date}({weekday})_共{count}場",
                    "本次通知開啟停車服務場次{send_date}({weekday})共{count}場。\n\n{targets}",
                    "open_internal_attachment",
                ),
                (
                    "close_internal",
                    "關閉案場通知-內部",
                    "【關閉案場通知-請各相關單位協助處理】共{count}場",
                    "本次關閉案場共{count}場。\n\n{targets}",
                    "close_internal_attachment",
                ),
                (
                    "suspend_internal",
                    "暫停服務通知",
                    "【暫停服務通知】共{count}場",
                    "本次暫停服務共{count}場。\n\n{targets}",
                    "suspend_attachment",
                ),
            ],
        )

    if qdf("SELECT COUNT(*) AS n FROM reason_param").iloc[0]["n"] == 0:
        exec_many(
            """
            INSERT INTO reason_param (action_kind, reason_text, sort_order, is_active)
            VALUES (?, ?, ?, ?)
            """,
            [
                ("暫停服務", "案場施工", 1, 1),
                ("暫停服務", "商業活動租用", 2, 1),
                ("暫停服務", "颱風", 3, 1),
                ("關閉服務", "履約到期", 1, 1),
                ("關閉服務", "地主回收", 2, 1),
                ("關閉服務", "業者轉換", 3, 1),
            ],
        )

    if qdf("SELECT COUNT(*) AS n FROM parking_lot").iloc[0]["n"] == 0:
        exec_many(
            """
            INSERT INTO parking_lot (lot_code, lot_name, dealer_code, region, address, operator_unit, business_status, service_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                ("P4T00004", "台中豐原停4-2停車場", "D001", "中一區", "台中市豐原區...", "台中維運站", "準備中", "啟用"),
                ("P4T00005", "台中豐原停5停車場", "D001", "中一區", "台中市豐原區...", "台中維運站", "營運中", "啟用"),
            ],
        )

def sidebar() -> str:
    if "page" not in st.session_state:
        st.session_state.page = "服務費:儀表板"

    with st.sidebar:
        st.markdown(
            '<div class="brand"><span class="brand-badge">SF</span><span>通路管理系統</span></div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="section-title">功能選單</div>', unsafe_allow_html=True)

        groups: Dict[str, List[str]] = {
            "上下線管理": ["路外停車案場分析表", "路外停車查詢", "停車服務案場匯入"], 
            "服務費管理": ["儀表板", "業者查詢", "服務費匯入"],
            "合約管理": ["儀表板", "合約查詢", "合約明細匯入"],
            "停車服務通知": ["總覽", "資料匯入", "信件預覽"],
            "維護專區": ["維護主檔", "維護參數", "維護排程"],
            "系統管理": ["發送紀錄", "SQL 設計", "業者名單匯入"],
        }

        for group_name, items in groups.items():
            with st.expander(group_name, expanded=True):
                for item in items:
                    # 依據群組為 page 名稱加上前綴，避免同名項目（如：儀表板、匯入）互相衝突
                    if group_name == "上下線管理":
                        unique_page_value = f"上下線:{item}"
                    elif group_name == "服務費管理":
                        unique_page_value = f"服務費:{item}"
                    elif group_name == "合約管理":
                        unique_page_value = f"合約:{item}"
                    else:
                        unique_page_value = item
                    
                    unique_button_key = f"nav_{group_name}_{item}"
                    if st.button(item, key=unique_button_key, use_container_width=True):
                        st.session_state.page = unique_page_value

        st.caption("資料庫：SQLite")
        return st.session_state.page

def read_upload(file) -> pd.DataFrame:
    filename = file.name.lower()
    if filename.endswith(".xlsx") or filename.endswith(".xls"):
        return pd.read_excel(file)

    if filename.endswith(".csv"):
        encodings = ["utf-8-sig", "utf-8", "cp950", "big5", "latin1"]
        last_error = None
        for enc in encodings:
            try:
                file.seek(0)
                return pd.read_csv(file, encoding=enc)
            except Exception as e:
                last_error = e
        raise last_error

    raise ValueError("不支援的檔案格式")

def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).replace("\n", "").replace("\r", "").replace(" ", "").strip() for c in df.columns]
    return df

def service_fee_clean_number(v):
    if pd.isna(v):
        return 0.0
    if isinstance(v, str):
        s = v.replace(",", "").strip()
        if s == "":
            return 0.0
        try:
            return float(s)
        except Exception:
            return 0.0
    try:
        return float(v)
    except Exception:
        return 0.0

SERVICE_FEE_RENAME_MAP = {
    "年月": "ym",
    "母公司編號": "parent_company_code",
    "經銷商編號": "dealer_code",
    "業者": "operator_name",
    "案場名稱": "operator_name",
    "遠通臨停佣金": "etag_temp_fee",
    "遠通月租佣金": "etag_monthly_fee",
    "遠通中獎通知": "etag_prize_fee",
    "APS繳費機(非現金)": "aps_non_cash",
    "APS繳費機(現金)": "aps_cash",
    "APS繳費機(非代收)": "aps_non_agent",
    "uTagGO易付": "utaggo_pay",
    "uTagGO停車": "utaggo_parking",
    "遠創中獎通知": "far_easystore_prize",
    "充電費": "charging_fee",
    "月租代收應收服務費": "monthly_collection_fee",
    "總服務費": "total_service_fee",
}

SERVICE_FEE_DB_COLS = [
    "ym",
    "parent_company_code",
    "dealer_code",
    "operator_name",
    "etag_temp_fee",
    "etag_monthly_fee",
    "etag_prize_fee",
    "aps_non_cash",
    "aps_cash",
    "aps_non_agent",
    "utaggo_pay",
    "utaggo_parking",
    "far_easystore_prize",
    "charging_fee",
    "monthly_collection_fee",
    "total_service_fee",
]

SERVICE_FEE_DISPLAY_MAP = {
    "ym": "年月",
    "parent_company_code": "母公司編號",
    "dealer_code": "經銷商編號",
    "operator_name": "業者",
    "etag_temp_fee": "遠通臨停佣金",
    "etag_monthly_fee": "遠通月租佣金",
    "etag_prize_fee": "遠通中獎通知",
    "aps_non_cash": "APS繳費機(非現金)",
    "aps_cash": "APS繳費機(現金)",
    "aps_non_agent": "APS繳費機(非代收)",
    "utaggo_pay": "uTagGO易付",
    "utaggo_parking": "uTagGO停車",
    "far_easystore_prize": "遠創中獎通知",
    "charging_fee": "充電費",
    "monthly_collection_fee": "月租代收應收服務費",
    "total_service_fee": "總服務費",
}

SERVICE_FEE_IMPORT_LOG_DISPLAY_MAP = {
    "filename": "檔名",
    "row_count": "筆數",
    "imported_at": "匯入時間",
}

def normalize_service_fee_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = normalize_columns(df).dropna(how="all").copy()
    if df.empty:
        return df

    df = df.rename(columns={k: v for k, v in SERVICE_FEE_RENAME_MAP.items() if k in df.columns})

    # D 欄共用：在本檔案中都統一放到 operator_name
    if "operator_name" not in df.columns and "案場名稱" in df.columns:
        df["operator_name"] = df["案場名稱"]

    required = ["ym", "operator_name"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        zh_map = {
            "ym": "年月",
            "operator_name": "業者名稱 / 場站名稱",
            "parent_company_code": "母公司編號",
            "dealer_code": "經銷商編號",
        }
        missing_zh = "、".join(zh_map.get(c, c) for c in missing)
        raise ValueError(f"資料格式錯誤：缺少必要欄位【{missing_zh}】")

    for c in ["parent_company_code", "dealer_code"]:
        if c not in df.columns:
            df[c] = ""
        df[c] = df[c].astype(str).str.strip()

    df["ym"] = df["ym"].astype(str).str.strip()
    df["operator_name"] = (
        df["operator_name"]
        .astype(str)
        .str.strip()
        .str.replace("?亭", "俥亭", regex=False)
        .str.replace("？亭", "俥亭", regex=False)
        .str.replace("?萊", "俥萊", regex=False)
        .str.replace("？萊", "俥萊", regex=False)
        .str.replace("俥亭停車", "俥亭", regex=False)
        .str.replace("俥萊停車", "俥萊", regex=False)
    )

    for c in [
        "etag_temp_fee",
        "etag_monthly_fee",
        "etag_prize_fee",
        "aps_non_cash",
        "aps_cash",
        "aps_non_agent",
        "utaggo_pay",
        "utaggo_parking",
        "far_easystore_prize",
        "charging_fee",
        "monthly_collection_fee",
        "total_service_fee",
    ]:
        if c not in df.columns:
            df[c] = 0
        df[c] = df[c].apply(service_fee_clean_number).fillna(0)

    calc_total = (
        df["etag_temp_fee"]
        + df["etag_monthly_fee"]
        + df["etag_prize_fee"]
        + df["aps_non_cash"]
        + df["aps_cash"]
        + df["aps_non_agent"]
        + df["utaggo_pay"]
        + df["utaggo_parking"]
        + df["far_easystore_prize"]
        + df["charging_fee"]
        + df["monthly_collection_fee"]
    )
    if "total_service_fee" not in df.columns or df["total_service_fee"].eq(0).all():
        df["total_service_fee"] = calc_total

    return df[SERVICE_FEE_DB_COLS].copy()

def save_service_fee_dataframe(df: pd.DataFrame, filename: str) -> None:
    init_db()
    normalized = normalize_service_fee_dataframe(df)
    imported_at = datetime.now(ZoneInfo("Asia/Taipei")).strftime("%Y-%m-%d %H:%M:%S")
    with get_conn() as conn:
        conn.execute("DELETE FROM service_fee")
        conn.execute("DELETE FROM service_fee_import_log")
        normalized.to_sql("service_fee", conn, if_exists="append", index=False)
        conn.execute(
            "INSERT INTO service_fee_import_log (filename, row_count, imported_at) VALUES (?, ?, ?)",
            (filename, int(len(normalized)), imported_at),
        )
        conn.commit()

def load_latest_service_fee() -> tuple[pd.DataFrame, Optional[str]]:
    if not table_exists("service_fee"):
        return pd.DataFrame(), None
    df = qdf("SELECT * FROM service_fee ORDER BY ym, operator_name")
    if df.empty:
        return df, None
    log = qdf("SELECT filename, row_count, imported_at FROM service_fee_import_log ORDER BY id DESC LIMIT 1")
    info = None
    if not log.empty:
        r = log.iloc[0]
        info = f"{r['filename']} / {int(r['row_count'])} 筆 / {r['imported_at']}"
    return df, info

def normalize_dealer_master_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = normalize_columns(df).dropna(how="all").copy()
    if df.empty:
        return df

    rename_map = {
        "經銷商代號": "dealer_code",
        "經銷商名稱": "dealer_name",
        "BD創辦人/開創者": "founder",
        "BD\n創辦人/開創者": "founder",
        "AO客戶代表": "ao_rep",
        "AO\n客戶代表": "ao_rep",
        "集團": "group_name",
        "區域": "region",
        "縣市": "city",
        "所屬行政區域": "admin_area",
        "聯絡電話": "phone",
    }
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})

    required = ["dealer_code", "dealer_name"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError("資料格式錯誤：缺少必要欄位【經銷商代號、經銷商名稱】")

    for c in ["dealer_code", "dealer_name", "founder", "ao_rep", "group_name", "region", "city", "admin_area", "phone"]:
        if c not in df.columns:
            df[c] = ""
        df[c] = df[c].fillna("").astype(str).str.strip()

    df["dealer_code"] = df["dealer_code"].str.replace(r"\s+", "", regex=True)
    df = df[df["dealer_code"] != ""].copy()

    cols = ["dealer_code", "dealer_name", "founder", "ao_rep", "group_name", "region", "city", "admin_area", "phone"]
    return df[cols].drop_duplicates(subset=["dealer_code"], keep="last").reset_index(drop=True)

def save_dealer_master_dataframe(df: pd.DataFrame, filename: str) -> None:
    normalized = normalize_dealer_master_dataframe(df)
    imported_at = datetime.now(ZoneInfo("Asia/Taipei")).strftime("%Y-%m-%d %H:%M:%S")
    with get_conn() as conn:
        conn.execute("DELETE FROM dealer_master")
        if not normalized.empty:
            normalized = normalized.copy()
            normalized["imported_at"] = imported_at
            normalized.to_sql("dealer_master", conn, if_exists="append", index=False)
        conn.commit()

def load_dealer_master() -> pd.DataFrame:
    if not table_exists("dealer_master"):
        return pd.DataFrame(columns=["dealer_code", "dealer_name", "founder", "ao_rep", "group_name", "region", "city", "admin_area", "phone", "imported_at"])
    return qdf("SELECT * FROM dealer_master ORDER BY dealer_code")

def enrich_service_fee_with_dealer_master(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df.copy()

    out = df.copy()
    master = load_dealer_master()
    if master.empty:
        out["dealer_name"] = ""
        out["ao_rep"] = ""
        out["group_name"] = ""
        return out

    master = master.drop_duplicates(subset=["dealer_code"], keep="last").copy()
    master = master.rename(columns={
        "dealer_name": "dealer_name_master",
        "ao_rep": "ao_rep_master",
        "group_name": "group_name_master",
    })

    out["parent_company_code"] = out.get("parent_company_code", "").astype(str).str.strip()
    out["dealer_code"] = out.get("dealer_code", "").astype(str).str.strip()

    out = out.merge(
        master[["dealer_code", "dealer_name_master", "ao_rep_master", "group_name_master"]],
        how="left",
        left_on="parent_company_code",
        right_on="dealer_code",
        suffixes=("", "_m"),
    )

    out["dealer_name"] = out.get("dealer_name_master", "").fillna("").astype(str)
    out["ao_rep"] = out.get("ao_rep_master", "").fillna("").astype(str)
    out["group_name"] = out.get("group_name_master", "").fillna("").astype(str)
    return out

def summarize_pie_data(df: pd.DataFrame, col: str, fallback_label: str = "未設定") -> pd.DataFrame:
    if df.empty or col not in df.columns:
        return pd.DataFrame(columns=["項目", "金額"])
    tmp = df.copy()
    tmp[col] = tmp[col].fillna("").astype(str).str.strip()
    tmp[col] = tmp[col].replace("", fallback_label)
    out = tmp.groupby(col, dropna=False)["total_service_fee"].sum().reset_index()
    out.columns = ["項目", "金額"]
    out = out[out["金額"] > 0].sort_values("金額", ascending=False).reset_index(drop=True)
    return out

def render_pie_shell(title: str, subtitle: str, summary_df: pd.DataFrame, height: int = 380) -> None:
    st.markdown(
        f"""
        <div class="chart-shell">
          <div class="chart-shell-title">
            <div>{title}</div>
            <div class="chart-shell-subtitle">{subtitle}</div>
          </div>
        """,
        unsafe_allow_html=True,
    )
    fig = go.Figure()
    if summary_df is not None and not summary_df.empty:
        fig.add_trace(
            go.Pie(
                labels=summary_df["項目"],
                values=summary_df["金額"],
                hole=0.62,
                sort=False,
                direction="clockwise",
                textinfo="percent",
                textposition="outside",
                textfont=dict(size=14),
                automargin=True,
                hovertemplate="%{label}<br>%{value:,.0f} 元<br>%{percent}<extra></extra>",
                marker=dict(colors=[
                    "#4F46E5", "#10B981", "#A78BFA", "#34D399", "#60A5FA",
                    "#F59E0B", "#EC4899", "#14B8A6", "#8B5CF6", "#22C55E"
                ]),
            )
        )
    fig.update_layout(
        height=height,
        margin=dict(l=0, r=0, t=10, b=0),
        showlegend=True,
        legend=dict(
            orientation="h",
            y=-0.12,
            x=0.5,
            xanchor="center",
            font=dict(size=12),
            title_text="",
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(size=13),
    )
    st.plotly_chart(fig, use_container_width=True, config={"responsive": True, "displaylogo": False})
    st.markdown("</div>", unsafe_allow_html=True)

def service_fee_display_df(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    disp = df.rename(columns=SERVICE_FEE_DISPLAY_MAP)
    cols = [v for v in SERVICE_FEE_DISPLAY_MAP.values() if v in disp.columns]
    return disp[cols]

def prepare_time_fields(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["ym"] = df["ym"].astype(str).str.strip()
    parts = df["ym"].str.split("/", n=1, expand=True)
    df["年份"] = parts[0].fillna("")
    df["月份"] = parts[1].fillna("")

    def q(m):
        try:
            mm = int(m)
            if mm <= 3:
                return "Q1"
            if mm <= 6:
                return "Q2"
            if mm <= 9:
                return "Q3"
            return "Q4"
        except Exception:
            return "N/A"

    df["季度"] = df["月份"].apply(q)
    df["年季"] = df["年份"] + " " + df["季度"]
    return df

def component_summary(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["項目", "金額", "佔比"])
    rows = [
        ("遠通臨停", float(df["etag_temp_fee"].sum() + df["etag_prize_fee"].sum())),
        ("遠通月租", float(df["etag_monthly_fee"].sum())),
        ("APS繳費機(非現金)", float(df["aps_non_cash"].sum())),
        ("APS繳費機(現金)", float(df["aps_cash"].sum())),
        ("APS繳費機(非代收)", float(df["aps_non_agent"].sum())),
        ("uTagGO易付", float(df["utaggo_pay"].sum())),
        ("uTagGO停車", float(df["utaggo_parking"].sum())),
        ("遠創中獎通知", float(df["far_easystore_prize"].sum())),
        ("充電費", float(df["charging_fee"].sum())),
        ("月租代收應收服務費", float(df["monthly_collection_fee"].sum())),
    ]
    comp = pd.DataFrame(rows, columns=["項目", "金額"])
    total = comp["金額"].sum() or 1
    comp["佔比"] = (comp["金額"] / total * 100).round(1).astype(str) + "%"
    return comp

def pick_period_view_df(df: pd.DataFrame, time_col: str, selected_time: str) -> tuple[pd.DataFrame, str]:
    if df.empty or time_col not in df.columns:
        return df.copy(), ""
    if selected_time != "全部":
        view = df[df[time_col].astype(str) == str(selected_time)].copy()
        return view, str(selected_time)

    periods = df[time_col].dropna().astype(str).tolist()
    if not periods:
        return df.copy(), ""
    latest = sorted(periods, reverse=True)[0]
    view = df[df[time_col].astype(str) == latest].copy()
    return view, latest

def render_component_legend(comp: pd.DataFrame) -> str:
    palette = ["#4F46E5", "#10B981", "#A78BFA", "#34D399", "#60A5FA", "#F59E0B", "#EC4899", "#14B8A6", "#8B5CF6", "#22C55E"]
    if comp.empty:
        return ""
    items = []
    for idx, (_, r) in enumerate(comp.iterrows()):
        color = palette[idx % len(palette)]
        pct = str(r.get("佔比", ""))
        items.append(
            f'<div class="comp-legend-item">'
            f'<span class="comp-legend-item-main">'
            f'<span class="comp-dot" style="background:{color};"></span>'
            f'<span class="comp-pct" style="color:{color};">{pct}</span>'
            f'<span class="comp-label">{r["項目"]}</span>'
            f'</span>'
            f'</div>'
        )
    return '<div class="comp-legend">' + ''.join(items) + '</div>'

def overall_total(df: pd.DataFrame) -> float:
    if "total_service_fee" in df.columns and float(df["total_service_fee"].sum()) != 0:
        return float(df["total_service_fee"].sum())
    return float(
        df["etag_temp_fee"].sum()
        + df["etag_monthly_fee"].sum()
        + df["etag_prize_fee"].sum()
        + df["aps_non_cash"].sum()
        + df["aps_cash"].sum()
        + df["aps_non_agent"].sum()
        + df["utaggo_pay"].sum()
        + df["utaggo_parking"].sum()
        + df["far_easystore_prize"].sum()
        + df["charging_fee"].sum()
        + df["monthly_collection_fee"].sum()
    )

def render_kpi_cards(df: pd.DataFrame) -> None:
    total = overall_total(df)
    far_park = float(df["etag_temp_fee"].sum() + df["etag_prize_fee"].sum())
    far_month = float(df["etag_monthly_fee"].sum())
    fei_park = float(
        df["aps_non_cash"].sum()
        + df["aps_cash"].sum()
        + df["aps_non_agent"].sum()
        + df["utaggo_pay"].sum()
        + df["utaggo_parking"].sum()
        + df["far_easystore_prize"].sum()
        + df["charging_fee"].sum()
    )
    fei_month = float(df["monthly_collection_fee"].sum())

    cols = st.columns(5)
    cards = [
        ("🚗", "遠通臨停服務費", far_park, "臨停應收 + 遠通中獎", False),
        ("📅", "遠通月租服務費", far_month, "月租應收佣金", False),
        ("📱", "遠創臨停服務費", fei_park, "uTagGO + APS + 充電", False),
        ("🏠", "遠創月租服務費", fei_month, "月租代收應收服務費", False),
        ("💰", "總服務費", total, "以上四項加總", True),
    ]
    for col, (icon, label, value, sub, total_flag) in zip(cols, cards):
        with col:
            klass = "kpi-card total" if total_flag else "kpi-card"
            st.markdown(
                f"""
                <div class="{klass}">
                    <div class="kpi-icon">{icon}</div>
                    <div class="kpi-label">{label}</div>
                    <div class="kpi-value">{money_wan(value)}</div>
                    <div class="kpi-sub">{sub}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

def render_top10_rankings(
    df: pd.DataFrame,
    group_col: str,
    title: str,
    period_label: str = "",
    top_n: int = 10,
) -> None:
    label_map = {
        "operator_name": "業者名稱",
        "ao_rep": "AO代表",
        "group_name": "所屬集團",
    }
    value_label = label_map.get(group_col, group_col)

    if df.empty or group_col not in df.columns or "total_service_fee" not in df.columns:
        st.info("沒有可顯示的排行榜資料。")
        return

    work = df[[group_col, "total_service_fee"]].copy()
    work[group_col] = (
        work[group_col]
        .fillna("")
        .astype(str)
        .str.strip()
        .replace("", "未設定")
    )

    top = (
        work.groupby(group_col, dropna=False)["total_service_fee"]
        .sum()
        .reset_index()
        .sort_values("total_service_fee", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )

    if top.empty:
        st.info("沒有可顯示的排行榜資料。")
        return

    total = float(top["total_service_fee"].sum()) or 1.0
    top["share"] = top["total_service_fee"] / total * 100

    rows = []
    for i, r in top.iterrows():
        width = max(2.0, min(100.0, float(r["share"]) * 12.0))
        rows.append(
            f"<tr>"
            f"<td><span class=\"rank-pill\">{i + 1}</span></td>"
            f"<td style=\"font-weight:700;\">{r[group_col]}</td>"
            f"<td style=\"font-weight:700; text-align:right;\">{money(r['total_service_fee'])}</td>"
            f"<td style=\"text-align:right; color:#64748b;\">{r['share']:.1f}%</td>"
            f"<td style=\"width:200px;\">"
            f"<div class=\"bar-track\"><div class=\"bar-fill\" style=\"width:{width:.0f}%;\"></div></div>"
            f"</td>"
            f"</tr>"
        )

    title_text = title
    if period_label:
        title_text += f"（{period_label}）"

    html = textwrap.dedent(
        f"""
        <div class="rank-card">
          <div class="rank-title">{title_text}</div>
          <table class="rank-table">
            <thead>
              <tr>
                <th style="width:70px;">排名</th>
                <th>{value_label}</th>
                <th style="width:160px; text-align:right;">總服務費</th>
                <th style="width:110px; text-align:right;">佔比</th>
                <th style="width:200px; text-align:center;">佔比圖</th>
              </tr>
            </thead>
            <tbody>{''.join(rows)}</tbody>
          </table>
        </div>
        """
    ).strip()
    st.markdown(html, unsafe_allow_html=True)

def page_overview() -> None:
    st.markdown('<div class="page-title">停車服務通知總覽</div>', unsafe_allow_html=True)
    st.caption("這是停車通知與服務費整合系統的總覽頁。")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("案場數", int(qdf("SELECT COUNT(*) AS n FROM parking_lot").iloc[0]["n"]))
    c2.metric("範本數", int(qdf("SELECT COUNT(*) AS n FROM mail_template").iloc[0]["n"]))
    c3.metric("排程數", int(qdf("SELECT COUNT(*) AS n FROM mail_schedule").iloc[0]["n"]))
    c4.metric("服務費筆數", int(qdf("SELECT COUNT(*) AS n FROM service_fee").iloc[0]["n"] if table_exists("service_fee") else 0))
    st.subheader("最近通知")
    df = qdf(
        """
        SELECT s.schedule_no, s.mail_item, s.send_at, s.status, t.template_name, g.group_name
        FROM mail_schedule s
        JOIN mail_template t ON t.id = s.template_id
        JOIN recipient_group g ON g.id = s.group_id
        ORDER BY s.created_at DESC
        LIMIT 10
        """
    )
    st.dataframe(df, use_container_width=True, hide_index=True)

def page_service_fee_dashboard() -> None:
    st.markdown('<div class="page-title">儀表板</div>', unsafe_allow_html=True)
    df, import_info = load_latest_service_fee()
    if df.empty:
        st.info("目前沒有服務費資料，請先到「服務費匯入」上傳 Excel。")
        return

    df = prepare_time_fields(df)
    df = enrich_service_fee_with_dealer_master(df)
    st.caption(f"資料來源：{import_info or '資料庫'}")

    topbar1, topbar2, topbar3 = st.columns([1.0, 1.3, 1.0])
    with topbar1:
        time_unit = st.radio("時間維度", ["按月", "按季", "按年"], index=1, horizontal=True)
    time_col = {"按月": "ym", "按季": "年季", "按年": "年份"}[time_unit]
    time_options = sorted(df[time_col].dropna().astype(str).unique().tolist(), reverse=True)

    with topbar2:
        selected_time = st.selectbox("選擇時間範圍", ["全部"] + time_options)
    with topbar3:
        # 業者下拉選單
        op_options = ["全部"] + sorted(df["operator_name"].fillna("").astype(str).str.strip().unique().tolist())
        op_options = [x for x in op_options if x]  # 移除空值
        selected_op = st.selectbox("選擇業者", op_options)

    fdf = df.copy()
    if selected_time != "全部":
        fdf = fdf[fdf[time_col].astype(str) == str(selected_time)].copy()
    if selected_op != "全部":
        fdf = fdf[fdf["operator_name"].astype(str).str.strip() == selected_op.strip()]

    if fdf.empty:
        st.warning("目前篩選條件下沒有資料。")
        return

    render_kpi_cards(fdf)
    st.write("")

    col_left, col_right = st.columns([1.7, 1.0])

    t_df = (
        fdf.groupby(time_col, dropna=False)
        .agg({
            "etag_temp_fee": "sum",
            "etag_monthly_fee": "sum",
            "etag_prize_fee": "sum",
            "aps_non_cash": "sum",
            "aps_cash": "sum",
            "aps_non_agent": "sum",
            "utaggo_pay": "sum",
            "utaggo_parking": "sum",
            "far_easystore_prize": "sum",
            "charging_fee": "sum",
            "monthly_collection_fee": "sum",
            "total_service_fee": "sum",
        })
        .reset_index()
        .sort_values(time_col)
    )

    t_df["遠通合計"] = (t_df["etag_temp_fee"] + t_df["etag_prize_fee"] + t_df["etag_monthly_fee"]) / 10000.0
    t_df["遠創合計"] = (
        t_df["aps_non_cash"]
        + t_df["aps_cash"]
        + t_df["aps_non_agent"]
        + t_df["utaggo_pay"]
        + t_df["utaggo_parking"]
        + t_df["far_easystore_prize"]
        + t_df["charging_fee"]
        + t_df["monthly_collection_fee"]
    ) / 10000.0

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=t_df[time_col],
            y=t_df["遠通合計"],
            name="遠通合計",
            mode="lines+markers",
            line=dict(width=3, color="#4F46E5", shape="spline", smoothing=1.15),
            marker=dict(size=6),
            hovertemplate="%{x}<br>遠通合計：$%{y:,.1f}萬<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=t_df[time_col],
            y=t_df["遠創合計"],
            name="遠創合計",
            mode="lines+markers",
            line=dict(width=3, color="#10B981", shape="spline", smoothing=1.15),
            marker=dict(size=6),
            hovertemplate="%{x}<br>遠創合計：$%{y:,.1f}萬<extra></extra>",
        )
    )
    fig.update_layout(
        height=420,
        autosize=True,
        margin=dict(l=10, r=10, t=10, b=10),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5, font=dict(size=13)),
        font=dict(size=13),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_xaxes(showgrid=True, gridcolor="#e5e7eb", tickfont=dict(size=11), title_font=dict(size=12))
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#e5e7eb",
        tickprefix="",
        ticksuffix="萬",
        tickformat=".0f",
        tickfont=dict(size=11),
        title_font=dict(size=12),
    )

    period_df, period_label = pick_period_view_df(fdf, time_col, selected_time)
    if period_df.empty:
        period_df = fdf.copy()

    comp = component_summary(period_df).copy()
    comp = comp[comp["金額"] > 0].reset_index(drop=True)

    c_left, c_right = st.columns([1.7, 1.0])
    with c_left:
        st.markdown(
            """
            <div class="chart-shell">
              <div class="chart-shell-title">
                <div>歷史趨勢分析（遠通 vs 遠創）</div>
                <div class="chart-shell-subtitle">支援按月、按季、按年篩選</div>
              </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(fig, use_container_width=True, config={"responsive": True, "displaylogo": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with c_right:
        render_pie_shell("服務費組成佔比", "百分比數字顯示於圖外", comp, height=380)

    st.write("")
    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    
    # 改成單列布局，往下長
    st.markdown("#### 前 10 大貢獻業者排行榜", unsafe_allow_html=True)
    render_top10_rankings(period_df, "operator_name", "", period_label=period_label)
    
    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    st.markdown("#### 前 10 大 AO 排行榜", unsafe_allow_html=True)
    render_top10_rankings(period_df, "ao_rep", "", period_label=period_label)
    
    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    st.markdown("#### 前 10 大集團排行榜", unsafe_allow_html=True)
    render_top10_rankings(period_df, "group_name", "", period_label=period_label)

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

def render_fee_rows_table(rows: list[tuple[str, float]]) -> pd.DataFrame:
    df = pd.DataFrame(
        {
            "項目": [label for label, _ in rows],
            "金額": [format_money_zero(value) for _, value in rows],
        }
    )
    def highlight_subtotal(row):
        if "小計" in str(row["項目"]):
            return ["background-color: #e8f4f8; font-weight: bold;"] * len(row)
        else:
            return [""] * len(row)
    return df.style.apply(highlight_subtotal, axis=1)

def render_detail_summary_cards(df: pd.DataFrame) -> None:
    total = overall_total(df)
    c1, c2, c3 = st.columns(3)
    c1.metric("筆數", f"{len(df):,}")
    c2.metric("總服務費", format_money_zero(total))
    c3.metric("年月數", f"{df['ym'].nunique():,}" if "ym" in df.columns else "0")

def render_service_fee_detail_cards(df: pd.DataFrame, title: str) -> None:
    if df.empty:
        st.info("目前沒有對應資料。")
        return

    far_total = float(df["etag_temp_fee"].sum() + df["etag_monthly_fee"].sum() + df["etag_prize_fee"].sum())
    far_rows = [
        ("遠通臨停", float(df["etag_temp_fee"].sum() + df["etag_prize_fee"].sum())),
        ("遠通月租", float(df["etag_monthly_fee"].sum())),
        ("遠通小計", far_total),
    ]

    fei_total = float(
        df["aps_non_cash"].sum()
        + df["aps_cash"].sum()
        + df["aps_non_agent"].sum()
        + df["utaggo_pay"].sum()
        + df["utaggo_parking"].sum()
        + df["far_easystore_prize"].sum()
        + df["charging_fee"].sum()
        + df["monthly_collection_fee"].sum()
    )
    fei_rows = [
        ("APS繳費機（非現金）", float(df["aps_non_cash"].sum())),
        ("APS繳費機（現金）", float(df["aps_cash"].sum())),
        ("APS繳費機（非代收）", float(df["aps_non_agent"].sum())),
        ("uTagGO易付", float(df["utaggo_pay"].sum())),
        ("uTagGO停車", float(df["utaggo_parking"].sum())),
        ("遠創中獎通知", float(df["far_easystore_prize"].sum())),
        ("充電費", float(df["charging_fee"].sum())),
        ("月租代收應收服務費", float(df["monthly_collection_fee"].sum())),
        ("遠創小計", fei_total),
    ]

    st.markdown(
        """
        <style>
        .summary-wrap{
            background:#ffffff;
            border:1px solid #e5e7eb;
            border-radius:22px;
            padding:1.2rem 1.4rem;
            margin-top:0.8rem;
            margin-bottom:1.2rem;
            box-shadow:0 4px 18px rgba(15,23,42,0.04);
        }
        .summary-title{
            font-size:1.65rem;
            font-weight:900;
            color:#0f172a;
            margin-bottom:0.25rem;
        }
        .summary-sub{
            font-size:0.82rem;
            color:#64748b;
            margin-bottom:1.2rem;
        }
        .summary-card{
            background:#f8fafc;
            border:1px solid #e2e8f0;
            border-radius:18px;
            padding:1rem 1.1rem;
            min-height:120px;
        }
        .summary-label{
            font-size:0.82rem;
            color:#64748b;
            font-weight:700;
            margin-bottom:0.4rem;
        }
        .summary-value{
            font-size:2rem;
            font-weight:900;
            color:#0f172a;
            line-height:1.1;
        }
        .summary-highlight{
            color:#4f46e5;
        }
        .detail-box{
            background:#ffffff;
            border:1px solid #e5e7eb;
            border-radius:18px;
            padding:1rem;
            box-shadow:0 1px 3px rgba(0,0,0,0.04);
            height:100%;
        }
        .detail-box h4{
            margin:0 0 0.75rem 0;
            font-size:1rem;
            font-weight:800;
            color:#0f172a;
        }
        .filter-tag{
            display:inline-block;
            background-color:#f0f7ff;
            border:1.5px solid #4f46e5;
            border-radius:8px;
            padding:0.5rem 0.8rem;
            margin:0.3rem 0.4rem 0.3rem 0;
            font-size:0.9rem;
            font-weight:600;
            color:#0f172a;
        }
        .filter-tags-container{
            margin:1rem 0 0.8rem 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="summary-wrap">', unsafe_allow_html=True)
    
    # Parse title to create filter tag display
    filter_pairs = title.split(" | ")
    filter_html = '<div class="filter-tags-container">'
    for pair in filter_pairs:
        filter_html += f'<span class="filter-tag">{pair}</span>'
    filter_html += '</div>'
    
    st.markdown(
        f"""
        <div class="summary-title">業者查詢</div>
        <div class="summary-sub">查詢結果</div>
        {filter_html}
        """,
        unsafe_allow_html=True,
    )

    # 解析 title 取得使用者選擇（例如: 'AO：... | 集團：... | 業者：... | 場站：... | 時間：...'
    selected_op = "全部"
    selected_lot = "全部"
    selected_time = ""
    for part in filter_pairs:
        if part.startswith("業者："):
            selected_op = part.split("業者：", 1)[1].strip()
        if part.startswith("場站："):
            selected_lot = part.split("場站：", 1)[1].strip()
        if part.startswith("時間："):
            selected_time = part.split("時間：", 1)[1].strip()

    # 計算業者數：若使用者選擇單一業者（非全部），則顯示 1；否則以 parent_company_code 或 operator_name 去重計算
    if selected_op and selected_op != "全部":
        operator_count = 1
    else:
        if "parent_company_code" in df.columns:
            operator_count = int(df["parent_company_code"].astype(str).str.strip().replace("", pd.NA).dropna().nunique())
            if operator_count == 0 and "operator_name" in df.columns:
                operator_count = int(df["operator_name"].astype(str).str.strip().replace("", pd.NA).dropna().nunique())
        else:
            operator_count = int(df["operator_name"].astype(str).str.strip().replace("", pd.NA).dropna().nunique()) if "operator_name" in df.columns else 0

    # 計算場站數：同理，若選單一場站則顯示 1，否則以 dealer_code 去重計算
    if selected_lot and selected_lot != "全部":
        lot_count = 1
    else:
        if "dealer_code" in df.columns:
            lot_count = int(df["dealer_code"].astype(str).str.strip().replace("", pd.NA).dropna().nunique())
        else:
            lot_count = int(len(df))

    # 年月數：改為顯示「查詢時間」文字（若空白則回退到 ym 的唯一數量）
    if selected_time:
        time_label = selected_time
    else:
        time_label = f"{df['ym'].nunique():,}" if "ym" in df.columns else "0"

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            f"""
            <div class="summary-card">
                <div class="summary-label">業者數</div>
                <div class="summary-value">{operator_count:,}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""
            <div class="summary-card">
                <div class="summary-label">場站數</div>
                <div class="summary-value summary-highlight">{lot_count:,}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f"""
            <div class="summary-card">
                <div class="summary-label">查詢時間</div>
                <div class="summary-value summary-highlight">{time_label}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    c3, c4 = st.columns(2)
    with c3:
        st.markdown('<div class="detail-box"><h4>遠通服務費</h4>', unsafe_allow_html=True)
        st.table(render_fee_rows_table(far_rows))
        st.markdown('</div>', unsafe_allow_html=True)

    with c4:
        st.markdown('<div class="detail-box"><h4>遠創服務費</h4>', unsafe_allow_html=True)
        st.table(render_fee_rows_table(fei_rows))
        st.markdown('<div style="height:0.75rem"></div>', unsafe_allow_html=True)
        sub_rows = [
            ("遠創臨停", float(
                df["aps_non_cash"].sum()
                + df["aps_cash"].sum()
                + df["aps_non_agent"].sum()
                + df["utaggo_pay"].sum()
                + df["utaggo_parking"].sum()
                + df["far_easystore_prize"].sum()
                + df["charging_fee"].sum()
            )),
            ("遠創月租", float(df["monthly_collection_fee"].sum())),
            ("遠創小計", fei_total),
        ]
        st.table(render_fee_rows_table(sub_rows))
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

def render_offline_parking_import():
    """3. 匯入 (專屬：停車服務案場大表匯入)"""
    # 畫面上方流線型標題
    st.markdown('<div class="page-title">⚙️ 上下線管理 &gt; 停車服務案場匯入</div>', unsafe_allow_html=True)
    st.markdown('<p class="subtle">請上傳「路外_停車案場營運分析管理」Excel 中的 <b>停車服務案場</b> 工作表，系統將自動校對欄位並批次同步至資料庫。</p>', unsafe_allow_html=True)
    
    # 注入圖一模式的專用外觀 CSS
    st.markdown("""
    <style>
        /* 仿真圖一的拖曳區域與虛線提示框 */
        .upload-template-box {
            border: 2px dashed #B8C6D6;
            background-color: #F8FAFC;
            border-radius: 8px;
            padding: 25px;
            text-align: center;
            margin-bottom: 25px;
        }
        .template-title {
            font-size: 16px;
            font-weight: 600;
            color: #1E293B;
            margin-bottom: 8px;
        }
        .template-desc {
            font-size: 13px;
            color: #64748B;
            margin-bottom: 15px;
        }
        .field-tag {
            display: inline-block;
            background-color: #E2E8F0;
            color: #334155;
            padding: 4px 10px;
            border-radius: 4px;
            font-size: 12px;
            margin: 3px;
            font-family: monospace;
            font-weight: 500;
        }
    </style>
    """, unsafe_allow_html=True)

    # 1. 顯示標準欄位規格卡片 (完美呈現圖一的規範風格)
    expected_fields = [
        "經銷商代碼",
        "業者名稱",
        "新業者",
        "AO",
        "服務據點代碼",
        "服務據點名稱",
        "案場類型",
        "停管設備",
        "維運站",
        "部門區域",
        "RBSO",
        "大車",
        "小車",
        "機車",
        "現場停車指引車輛出入口",
        "現場停車指引繳費機周邊",
        "現場停車指引行人動線",
        "停車場案場分級",
        "服務驗證日",
        "問題歸類",
        "問題原因",
        "問題反應",
        "案場啟用日",
        "案場關閉日",
        "關閉原因",
        "關場說明",
        "承接業者",
        "服務延續狀態",
        "服務延續開啟日期",
    ]
    expected_storage_fields = [field.replace("\n", "").replace("\r", "").replace(" ", "").strip() for field in expected_fields]
    parking_column_aliases = {
        "經銷商": "經銷商代碼",
    }

    def normalize_parking_import_column(value) -> str:
        if pd.isna(value):
            return ""
        return str(value).replace("\n", "").replace("\r", "").replace(" ", "").strip()

    def canonical_parking_import_column(value) -> str:
        normalized = normalize_parking_import_column(value)
        return parking_column_aliases.get(normalized, normalized)

    def read_parking_service_lots_excel(uploaded_file, expected_cols: list[str]) -> tuple[pd.DataFrame, str, int, list[str]]:
        uploaded_file.seek(0)
        xls = pd.ExcelFile(uploaded_file)
        best_sheet = xls.sheet_names[0]
        best_header_idx = 0
        best_matches: list[str] = []
        expected_set = set(expected_cols)

        for sheet_name in xls.sheet_names:
            preview = pd.read_excel(xls, sheet_name=sheet_name, header=None, nrows=80)
            for idx, row in preview.iterrows():
                cols = [canonical_parking_import_column(v) for v in row.tolist()]
                matches = sorted({c for c in cols if c in expected_set})
                if len(matches) > len(best_matches):
                    best_sheet = sheet_name
                    best_header_idx = int(idx)
                    best_matches = matches

        uploaded_file.seek(0)
        df = pd.read_excel(uploaded_file, sheet_name=best_sheet, header=best_header_idx)
        df.columns = [canonical_parking_import_column(c) for c in df.columns]
        return df, best_sheet, best_header_idx + 1, best_matches
    
    template_info = f"""
    <div class="upload-template-box">
        <div class="template-title">📋 停車服務案場 - Excel 欄位檢核標準</div>
        <div class="template-desc">系統會自動解析上傳檔案，請確保您的工作表（Sheet）首行包含以下完整關鍵欄位：</div>
        <div>
            {"".join([f'<span class="field-tag">{("經銷商代碼 / 經銷商" if f == "經銷商代碼" else f).replace(chr(10), "<br>")}</span>' for f in expected_fields])}
        </div>
    </div>
    """
    st.markdown(template_info, unsafe_allow_html=True)

    # 2. 實作圖一模式的拖曳上傳區塊
    with st.container():
        st.markdown('<div class="content-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">📤 拖曳或點擊上傳 Excel 檔案</div>', unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader(
            "將檔案拖曳至此，或點擊「Browse files」選取檔案", 
            type=["xlsx", "xls"], 
            key="parking_service_lots_uploader",
            label_visibility="collapsed"  # 隱藏 Streamlit 預設標籤，完全交由上方的客製化 UI 呈現
        )
        
        if uploaded_file is not None:
            st.success(f"🎵 成功偵測到上傳檔案: {uploaded_file.name}")
            
            try:
                df, sheet_name, header_row, matched_fields = read_parking_service_lots_excel(uploaded_file, expected_storage_fields)
                st.caption(f"系統自動偵測工作表「{sheet_name}」第 {header_row} 列為欄位列，已比對到 {len(matched_fields)} / {len(expected_storage_fields)} 個欄位。")
                
                # 交叉比對上傳大表與我們設定的標準欄位
                missing_fields = [f for f in expected_storage_fields if f not in df.columns]
                
                if len(missing_fields) == 0:
                    st.markdown('<div style="color: #1E9E6A; font-weight: 600; font-size: 15px; margin-bottom: 12px;">✅ 欄位自動檢核通過！完美契合大表標準結構。</div>', unsafe_allow_html=True)
                    
                    # 畫面呈現：前 5 筆高質感預覽數據
                    st.markdown("##### 🔍 匯入資料預覽 (僅顯示前 5 筆與核心核對欄位)")
                    st.dataframe(df[expected_storage_fields].head(5), use_container_width=True, hide_index=True)
                    
                    # 點擊確認寫入資料庫按鈕
                    c1, _ = st.columns([1, 4])
                    with c1:
                        if st.button("確認寫入資料庫", type="primary", use_container_width=True, key="btn_confirm_parking_import"):
                            with st.spinner("系統正在處理高容量數據並安全同步至 SQLite..."):
                                try:
                                    # 建立連線並寫入對應的資料表
                                    conn = sqlite3.connect(DB_PATH)
                                    # 僅儲存我們有定義並校對成功的標準欄位資料
                                    df_to_save = df[expected_storage_fields].copy()
                                    conn.execute("DROP TABLE IF EXISTS parking_service_lots")
                                    df_to_save.to_sql("parking_service_lots", conn, if_exists="replace", index=False)
                                    conn.close()
                                    
                                    st.balloons()
                                    st.success(f"✨ 數據匯入完成！已成功將 {len(df_to_save)} 筆停車服務案場主檔同步更新。")
                                except Exception as db_err:
                                    st.error(f"資料庫寫入失敗，請檢查資料庫結構。詳細錯誤: {db_err}")
                else:
                    # 嚴格防錯警告：如果缺少關鍵欄位，鎖定寫入按鈕
                    st.error("❌ 檔案欄位不匹配！系統拒絕執行匯入流程。")
                    st.markdown("**大表中缺失之必要欄位：**")
                    for mf in missing_fields:
                        st.markdown(f"- <span style='color:#D1495B; font-family:monospace; font-weight:bold;'>{mf}</span>", unsafe_allow_html=True)
                    with st.expander("查看系統實際讀到的欄位"):
                        st.write(list(df.columns))
                    st.info("💡 <b>貼心提醒：</b> 系統會自動掃描每個工作表前 80 列尋找欄位列；若仍失敗，請確認欄位名稱是否有不同字詞或合併儲存格。")
                    
            except Exception as e:
                st.error(f"💥 解析 Excel 時發生異常，可能選錯了 Sheet。錯誤原因: {e}")
                
        else:
            # 初始無檔案上傳時的導引說明
            st.markdown("""
            <div style="padding: 12px; border-left: 4px solid #0B5FAE; background-color: #F0F7FF; color: #08406F; font-size: 13px;">
                💡 <b>快速作業提示：</b> 您可以直接將本地電腦中的「路外_停車案場營運分析管理_0611.xlsx」拖拽投入上方虛線框內。系統會精準略過開頭公式，自動捕捉「經銷商代碼」、「服務據點名稱」等標準主檔欄位。
            </div>
            """, unsafe_allow_html=True)
            
        st.markdown('</div>', unsafe_allow_html=True)

def _lookup_label(code: str, name: str) -> str:
    code = str(code).strip()
    name = str(name).strip()
    if code and name and name.lower() != "nan":
        return f"{code}｜{name}"
    return code or name or "未設定"

def build_operator_select_options(df: pd.DataFrame) -> list[str]:
    if df.empty:
        return ["全部"]

    work = df.copy()
    work["parent_company_code"] = work["parent_company_code"].astype(str).str.strip()
    work["dealer_name"] = work.get("dealer_name", "").astype(str).str.strip()
    work = work[work["parent_company_code"] != ""].copy()
    if work.empty:
        return ["全部"]

    op_df = work[["parent_company_code", "dealer_name"]].drop_duplicates().sort_values(["parent_company_code", "dealer_name"], ascending=True)
    options = [_lookup_label(r["parent_company_code"], r.get("dealer_name", "")) for _, r in op_df.iterrows()]
    return ["全部"] + options

def build_group_select_options(df: pd.DataFrame, selected_ao: str = "全部") -> list[str]:
    """根據選定的 AO 構建集團選項"""
    if df.empty:
        return ["全部"]
    
    work = df.copy()
    if selected_ao != "全部" and "ao_rep" in work.columns:
        work = work[work["ao_rep"].astype(str).str.strip() == selected_ao].copy()
    
    if work.empty:
        return ["全部"]
    
    group_options = sorted([v for v in work.get("group_name", pd.Series(dtype=str)).fillna("").astype(str).str.strip().unique().tolist() if v])
    return ["全部"] + group_options

def build_operator_select_options_filtered(df: pd.DataFrame, selected_ao: str = "全部", selected_group: str = "全部") -> list[str]:
    """根據選定的 AO 和集團構建業者選項"""
    if df.empty:
        return ["全部"]

    work = df.copy()
    
    if selected_ao != "全部" and "ao_rep" in work.columns:
        work = work[work["ao_rep"].astype(str).str.strip() == selected_ao].copy()
    
    if selected_group != "全部" and "group_name" in work.columns:
        work = work[work["group_name"].astype(str).str.strip() == selected_group].copy()
    
    if work.empty:
        return ["全部"]

    work["parent_company_code"] = work["parent_company_code"].astype(str).str.strip()
    work["dealer_name"] = work.get("dealer_name", "").astype(str).str.strip()
    work = work[work["parent_company_code"] != ""].copy()
    
    if work.empty:
        return ["全部"]

    op_df = work[["parent_company_code", "dealer_name"]].drop_duplicates().sort_values(["parent_company_code", "dealer_name"], ascending=True)
    options = [_lookup_label(r["parent_company_code"], r.get("dealer_name", "")) for _, r in op_df.iterrows()]
    return ["全部"] + options

def build_lot_select_options(df: pd.DataFrame, selected_operator: str = "全部", selected_ao: str = "全部", selected_group: str = "全部") -> list[str]:
    if df.empty:
        return ["全部"]

    work = df.copy()
    if selected_operator != "全部":
        if "｜" in selected_operator:
            parent_code = selected_operator.split("｜", 1)[0].strip()
        else:
            parent_code = selected_operator.strip()
        work = work[work["parent_company_code"].astype(str).str.strip() == parent_code].copy()

    if selected_ao != "全部" and "ao_rep" in work.columns:
        work = work[work["ao_rep"].astype(str).str.strip() == selected_ao].copy()
    if selected_group != "全部" and "group_name" in work.columns:
        work = work[work["group_name"].astype(str).str.strip() == selected_group].copy()

    if work.empty:
        return ["全部"]

    lot_df = work[["dealer_code", "operator_name"]].fillna("").astype(str).drop_duplicates().sort_values(["dealer_code", "operator_name"], ascending=True)
    options = [_lookup_label(r["dealer_code"], r["operator_name"]) for _, r in lot_df.iterrows()]
    return ["全部"] + options

def page_operator_lookup() -> None:
    st.title("業者明細查詢")
    st.caption("先選時間，再用 AO／集團／業者／場站進行篩選。")

    df, _ = load_latest_service_fee()
    if df.empty:
        st.warning("目前沒有服務費資料。")
        return

    df = prepare_time_fields(df)
    df = enrich_service_fee_with_dealer_master(df)

    time_unit = st.radio("時間維度", ["按月", "按季", "按年"], horizontal=True, key="lookup_time_unit")
    time_col = {"按月": "ym", "按季": "年季", "按年": "年份"}[time_unit]
    time_options = sorted(df[time_col].dropna().astype(str).unique().tolist(), reverse=True)
    selected_time = st.selectbox("選擇時間範圍", ["全部"] + time_options, key="lookup_time_range")

    view = df.copy()
    if selected_time != "全部":
        view = view[view[time_col].astype(str) == str(selected_time)].copy()

    if view.empty:
        st.warning("目前所選時間範圍沒有資料。")
        return

    ao_options = ["全部"] + sorted([v for v in view.get("ao_rep", pd.Series(dtype=str)).fillna("").astype(str).str.strip().unique().tolist() if v])

    c1, c2, c3, c4 = st.columns([1, 1, 1.2, 1.2])
    with c1:
        selected_ao = st.selectbox("AO", ao_options, key="lookup_ao")
    
    # 根據 AO 動態更新集團選項
    with c2:
        group_options = build_group_select_options(view, selected_ao)
        selected_group = st.selectbox("集團", group_options, key="lookup_group")
    
    # 根據 AO 和集團動態更新業者選項
    with c3:
        op_options = build_operator_select_options_filtered(view, selected_ao, selected_group)
        selected_op = st.selectbox("業者查詢", op_options, key="op_lookup_operator")
    
    # 根據 AO、集團、業者動態更新場站選項
    with c4:
        lot_options = build_lot_select_options(view, selected_op, selected_ao, selected_group)
        selected_lot = st.selectbox("場站查詢", lot_options, key="op_lookup_lot")

    result_df = view.copy()
    if selected_ao != "全部":
        result_df = result_df[result_df["ao_rep"].astype(str).str.strip() == selected_ao].copy()
    if selected_group != "全部":
        result_df = result_df[result_df["group_name"].astype(str).str.strip() == selected_group].copy()

    if selected_op != "全部":
        parent_code = selected_op.split("｜", 1)[0].strip() if "｜" in selected_op else selected_op.strip()
        result_df = result_df[result_df["parent_company_code"].astype(str).str.strip() == parent_code].copy()

    if selected_lot != "全部":
        if "｜" in selected_lot:
            dealer_code, operator_name = selected_lot.split("｜", 1)
            dealer_code = dealer_code.strip()
            operator_name = operator_name.strip()
            result_df = result_df[
                (result_df["dealer_code"].astype(str).str.strip() == dealer_code)
                & (result_df["operator_name"].astype(str).str.strip() == operator_name)
            ].copy()
        else:
            token = selected_lot.strip()
            result_df = result_df[
                (result_df["dealer_code"].astype(str).str.strip() == token)
                | (result_df["operator_name"].astype(str).str.strip() == token)
            ].copy()

    if result_df.empty:
        st.warning("目前查詢條件沒有資料。")
        return

    title = f"AO：{selected_ao} | 集團：{selected_group} | 業者：{selected_op} | 場站：{selected_lot} | 時間：{selected_time}"
    render_service_fee_detail_cards(result_df, title)

def page_service_fee_import() -> None:
    st.markdown('<div class="page-title">服務費匯入</div>', unsafe_allow_html=True)
    st.write("上傳 Excel 後，會覆蓋寫入資料庫；Web 與 LINE 之後都讀這份資料。")

    file = st.file_uploader("上傳服務費 Excel / CSV", type=["xlsx", "xls", "csv"])
    if file is not None:
        raw_df = read_upload(file)
        try:
            preview_df = normalize_service_fee_dataframe(raw_df)
        except Exception as e:
            st.error(f"資料格式錯誤：{e}")
            return

        st.caption("預覽（已整理欄位與金額格式）")
        st.dataframe(service_fee_display_df(preview_df).head(20), use_container_width=True, hide_index=True)

        c1, c2, c3 = st.columns(3)
        c1.metric("筆數", f"{len(preview_df):,}")
        c2.metric("總服務費合計", money(preview_df["total_service_fee"].sum()))
        c3.metric("業者數", f"{preview_df['operator_name'].nunique():,}")

        if st.button("存入資料庫", use_container_width=True):
            try:
                save_service_fee_dataframe(raw_df, file.name)
                st.success("已存入資料庫")
                st.rerun()
            except Exception as e:
                st.error(f"存入失敗：{e}")

    if table_exists("service_fee_import_log"):
        log_df = qdf("SELECT * FROM service_fee_import_log ORDER BY id DESC LIMIT 5")
        if not log_df.empty:
            st.subheader("最近匯入紀錄")
            st.dataframe(
                log_df.rename(columns=SERVICE_FEE_IMPORT_LOG_DISPLAY_MAP),
                use_container_width=True,
                hide_index=True,
            )

def page_dealer_master_import() -> None:
    st.markdown('<div class="page-title">業者名單匯入</div>', unsafe_allow_html=True)
    st.write("上傳『業者名單』Excel 後，會覆蓋更新業者對照資料，供業者查詢與儀表板 AO／集團圖表使用。")

    file = st.file_uploader("上傳業者名單 Excel / CSV", type=["xlsx", "xls", "csv"])
    if file is not None:
        raw_df = read_upload(file)
        try:
            preview_df = normalize_dealer_master_dataframe(raw_df)
        except Exception as e:
            st.error(f"資料格式錯誤：{e}")
            return

        st.caption("預覽（已整理欄位）")
        st.dataframe(preview_df.head(30), use_container_width=True, hide_index=True)

        c1, c2, c3 = st.columns(3)
        c1.metric("筆數", f"{len(preview_df):,}")
        c2.metric("經銷商代號數", f"{preview_df['dealer_code'].nunique():,}")
        c3.metric("AO 數", f"{preview_df['ao_rep'].replace('', '未設定').nunique():,}")

        if st.button("存入業者名單", use_container_width=True):
            try:
                save_dealer_master_dataframe(raw_df, file.name)
                st.success("已存入業者名單")
                st.rerun()
            except Exception as e:
                st.error(f"存入失敗：{e}")

    master_df = load_dealer_master()
    if not master_df.empty:
        st.subheader("目前業者名單")
        st.dataframe(master_df, use_container_width=True, hide_index=True)

def page_data_import() -> None:
    st.markdown('<div class="page-title">資料匯入</div>', unsafe_allow_html=True)
    st.write("匯入停車場明細與待發送清單。")

    tab1, tab2 = st.tabs(["停車場明細", "待發送清單"])

    with tab1:
        st.caption("必要欄位：lot_code, lot_name")
        file = st.file_uploader("上傳停車場明細 Excel/CSV", type=["xlsx", "csv"], key="lot_upload")
        if file is not None:
            df = read_upload(file)
            st.dataframe(df, use_container_width=True, hide_index=True)
            if st.button("匯入停車場明細", key="import_lots"):
                need = {"lot_code", "lot_name"}
                if not need.issubset(df.columns):
                    st.error(f"缺少欄位：{', '.join(sorted(need - set(df.columns)))}")
                else:
                    rows = []
                    for _, r in df.iterrows():
                        rows.append(
                            (
                                str(r.get("lot_code", "")).strip(),
                                str(r.get("lot_name", "")).strip(),
                                str(r.get("dealer_code", "")).strip(),
                                str(r.get("region", "")).strip(),
                                str(r.get("address", "")).strip(),
                                str(r.get("operator_unit", "")).strip(),
                                str(r.get("business_status", "營運中")).strip(),
                                str(r.get("service_status", "啟用")).strip(),
                            )
                        )
                    exec_many(
                        """
                        INSERT INTO parking_lot
                        (lot_code, lot_name, dealer_code, region, address, operator_unit, business_status, service_status)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(lot_code) DO UPDATE SET
                            lot_name=excluded.lot_name,
                            dealer_code=excluded.dealer_code,
                            region=excluded.region,
                            address=excluded.address,
                            operator_unit=excluded.operator_unit,
                            business_status=excluded.business_status,
                            service_status=excluded.service_status,
                            updated_at=CURRENT_TIMESTAMP
                        """,
                        rows,
                    )
                    st.success(f"匯入完成，共 {len(rows)} 筆")

    with tab2:
        st.caption("必要欄位：schedule_no, lot_code, close_start, close_end, reason")
        file = st.file_uploader("上傳待發送清單 Excel/CSV", type=["xlsx", "csv"], key="schedule_upload")
        if file is not None:
            df = read_upload(file)
            st.dataframe(df, use_container_width=True, hide_index=True)
            if st.button("匯入待發送清單", key="import_schedules"):
                need = {"lot_code", "close_start", "close_end", "reason"}
                if not need.issubset(df.columns):
                    st.error(f"缺少欄位：{', '.join(sorted(need - set(df.columns)))}")
                else:
                    template_id = int(qdf("SELECT id FROM mail_template ORDER BY id LIMIT 1").iloc[0]["id"])
                    group_id = int(qdf("SELECT id FROM recipient_group ORDER BY id LIMIT 1").iloc[0]["id"])
                    created = 0
                    for idx, r in df.iterrows():
                        lot_code = str(r.get("lot_code", "")).strip()
                        lot = qdf("SELECT * FROM parking_lot WHERE lot_code=?", (lot_code,))
                        if lot.empty:
                            continue
                        schedule_no = str(r.get("schedule_no") or f"SCH-{date.today().strftime('%Y%m%d')}-{idx+1:03d}")
                        exec_sql(
                            """
                            INSERT INTO mail_schedule
                            (mail_item, schedule_no, template_id, group_id, send_at, reply_deadline, service_effective_date, urgent_flag, status, created_by)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'draft', ?)
                            ON CONFLICT(schedule_no) DO UPDATE SET
                                mail_item=excluded.mail_item,
                                template_id=excluded.template_id,
                                group_id=excluded.group_id,
                                send_at=excluded.send_at,
                                reply_deadline=excluded.reply_deadline,
                                service_effective_date=excluded.service_effective_date,
                                urgent_flag=excluded.urgent_flag,
                                updated_at=CURRENT_TIMESTAMP
                            """,
                            (
                                str(r.get("mail_item") or "關閉服務通知"),
                                schedule_no,
                                template_id,
                                group_id,
                                str(r.get("send_at") or f"{date.today()} 14:00:00"),
                                str(r.get("reply_deadline") or ""),
                                str(r.get("service_effective_date") or ""),
                                int(r.get("urgent_flag") or 0),
                                str(r.get("created_by") or "system"),
                            ),
                        )
                        sid = int(qdf("SELECT id FROM mail_schedule WHERE schedule_no=?", (schedule_no,)).iloc[0]["id"])
                        exec_sql("DELETE FROM mail_schedule_target WHERE schedule_id=?", (sid,))
                        exec_sql(
                            """
                            INSERT INTO mail_schedule_target
                            (schedule_id, lot_code, lot_name, dealer_code, region, business_status, service_status, sort_order, is_selected)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)
                            """,
                            (
                                sid,
                                lot_code,
                                str(lot.iloc[0]["lot_name"]),
                                lot.iloc[0]["dealer_code"],
                                lot.iloc[0]["region"],
                                lot.iloc[0]["business_status"],
                                lot.iloc[0]["service_status"],
                                idx + 1,
                            ),
                        )
                        created += 1
                    st.success(f"匯入完成，共 {created} 筆")

def page_mail_preview() -> None:
    st.markdown('<div class="page-title">信件預覽</div>', unsafe_allow_html=True)
    df = qdf(
        """
        SELECT s.id, s.schedule_no, s.mail_item, s.send_at, s.status, t.template_name
        FROM mail_schedule s
        JOIN mail_template t ON t.id = s.template_id
        ORDER BY s.created_at DESC
        """
    )
    if df.empty:
        st.info("目前沒有排程資料。")
        return

    chosen = st.selectbox("選擇排程", df["schedule_no"].tolist())
    row = df[df["schedule_no"] == chosen].iloc[0]
    sid = int(row["id"])

    s = qdf(
        """
        SELECT s.*, t.subject_tpl, t.body_tpl, g.to_emails, g.cc_emails, g.bcc_emails, g.group_name
        FROM mail_schedule s
        JOIN mail_template t ON t.id = s.template_id
        JOIN recipient_group g ON g.id = s.group_id
        WHERE s.id=?
        """,
        (sid,),
    ).iloc[0]
    targets = qdf("SELECT * FROM mail_schedule_target WHERE schedule_id=? ORDER BY sort_order, lot_code", (sid,))
    count = len(targets)
    send_date = datetime.fromisoformat(str(s["send_at"])) if str(s["send_at"]) else datetime.now()
    ctx = {
        "count": count,
        "send_date": send_date.strftime("%Y/%m/%d"),
        "weekday": f"{weekday_zh(send_date.date())}",
        "targets": "\n".join(
            f"{i+1}. {r['lot_code']}｜{r['lot_name']}｜{r.get('dealer_code','')}" for i, r in targets.iterrows()
        ),
        "reply_deadline": s["reply_deadline"] or "",
        "service_effective_date": s["service_effective_date"] or "",
    }
    subject = s["subject_tpl"].format(**ctx)
    body = s["body_tpl"].format(**ctx)

    left, right = st.columns([0.35, 0.65])
    with left:
        st.subheader("收件資訊")
        st.write(f"**群組：** {s['group_name']}")
        st.write(f"**To：** {s['to_emails']}")
        st.write(f"**CC：** {s['cc_emails']}")
        st.write(f"**狀態：** {s['status']}")
        st.write(f"**發送時間：** {s['send_at']}")
        st.write(f"**排程編號：** {s['schedule_no']}")
        if st.button("標記待送", use_container_width=True):
            exec_sql("UPDATE mail_schedule SET status='scheduled', updated_at=CURRENT_TIMESTAMP WHERE id=?", (sid,))
            st.success("已標記為排程中")
        if st.button("模擬送出", use_container_width=True):
            exec_sql(
                """
                INSERT INTO send_log (schedule_id, action_type, send_status, sent_at, error_message, mail_subject, recipients_to, recipients_cc)
                VALUES (?, 'send', 'success', ?, NULL, ?, ?, ?)
                """,
                (sid, datetime.now().isoformat(timespec="seconds"), subject, s["to_emails"], s["cc_emails"]),
            )
            exec_sql("UPDATE mail_schedule SET status='sent', updated_at=CURRENT_TIMESTAMP WHERE id=?", (sid,))
            st.success("已寫入模擬寄送紀錄")

    with right:
        st.subheader("主旨")
        st.code(subject)
        st.subheader("內文")
        st.text(body)
        st.subheader("明細")
        st.dataframe(targets, use_container_width=True, hide_index=True)

def page_master() -> None:
    st.markdown('<div class="page-title">維護主檔</div>', unsafe_allow_html=True)
    tab1, tab2, tab3 = st.tabs(["停車場主檔", "收件群組", "信件範本"])

    with tab1:
        df = qdf("SELECT * FROM parking_lot ORDER BY lot_code")
        st.dataframe(df, use_container_width=True, hide_index=True)
        with st.form("lot_form"):
            c1, c2, c3 = st.columns(3)
            with c1:
                lot_code = st.text_input("lot_code")
                dealer_code = st.text_input("dealer_code")
                business_status = st.selectbox("business_status", ["準備中", "營運中", "暫停中", "關閉中"])
            with c2:
                lot_name = st.text_input("lot_name")
                region = st.selectbox("region", ["北一區", "北二區", "中一區", "中二區", "南一區", "南二區"])
                service_status = st.selectbox("service_status", ["啟用", "暫停", "關閉"])
            with c3:
                address = st.text_input("address")
                operator_unit = st.text_input("operator_unit")
                is_active = st.selectbox("is_active", [1, 0], format_func=lambda x: "啟用" if x == 1 else "停用")
            ok = st.form_submit_button("儲存")
        if ok and lot_code and lot_name:
            exec_sql(
                """
                INSERT INTO parking_lot (lot_code, lot_name, dealer_code, region, address, operator_unit, business_status, service_status, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(lot_code) DO UPDATE SET
                    lot_name=excluded.lot_name,
                    dealer_code=excluded.dealer_code,
                    region=excluded.region,
                    address=excluded.address,
                    operator_unit=excluded.operator_unit,
                    business_status=excluded.business_status,
                    service_status=excluded.service_status,
                    is_active=excluded.is_active,
                    updated_at=CURRENT_TIMESTAMP
                """,
                (lot_code, lot_name, dealer_code, region, address, operator_unit, business_status, service_status, is_active),
            )
            st.success("已儲存")

    with tab2:
        df = qdf("SELECT * FROM recipient_group ORDER BY group_name")
        st.dataframe(df, use_container_width=True, hide_index=True)
        with st.form("group_form"):
            c1, c2 = st.columns(2)
            with c1:
                group_name = st.text_input("group_name")
                to_emails = st.text_area("to_emails")
                cc_emails = st.text_area("cc_emails")
            with c2:
                bcc_emails = st.text_area("bcc_emails")
                notes = st.text_input("notes")
                is_active = st.selectbox("is_active", [1, 0], format_func=lambda x: "啟用" if x == 1 else "停用")
            ok = st.form_submit_button("儲存群組")
        if ok and group_name and to_emails:
            exec_sql(
                """
                INSERT INTO recipient_group (group_name, to_emails, cc_emails, bcc_emails, notes, is_active)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(group_name) DO UPDATE SET
                    to_emails=excluded.to_emails,
                    cc_emails=excluded.cc_emails,
                    bcc_emails=excluded.bcc_emails,
                    notes=excluded.notes,
                    is_active=excluded.is_active,
                    updated_at=CURRENT_TIMESTAMP
                """,
                (group_name, to_emails, cc_emails, bcc_emails, notes, is_active),
            )
            st.success("已儲存")

    with tab3:
        df = qdf("SELECT * FROM mail_template ORDER BY template_key")
        st.dataframe(df, use_container_width=True, hide_index=True)
        with st.form("template_form"):
            c1, c2 = st.columns(2)
            with c1:
                template_key = st.text_input("template_key")
                template_name = st.text_input("template_name")
                subject_tpl = st.text_input("subject_tpl")
            with c2:
                attachment_rule = st.text_input("attachment_rule")
                is_active = st.selectbox("is_active", [1, 0], format_func=lambda x: "啟用" if x == 1 else "停用")
                body_tpl = st.text_area("body_tpl", height=180)
            ok = st.form_submit_button("儲存範本")
        if ok and template_key and template_name and subject_tpl and body_tpl:
            exec_sql(
                """
                INSERT INTO mail_template (template_key, template_name, subject_tpl, body_tpl, attachment_rule, is_active)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(template_key) DO UPDATE SET
                    template_name=excluded.template_name,
                    subject_tpl=excluded.subject_tpl,
                    body_tpl=excluded.body_tpl,
                    attachment_rule=excluded.attachment_rule,
                    is_active=excluded.is_active,
                    updated_at=CURRENT_TIMESTAMP
                """,
                (template_key, template_name, subject_tpl, body_tpl, attachment_rule, is_active),
            )
            st.success("已儲存")

def page_params() -> None:
    st.markdown('<div class="page-title">維護參數</div>', unsafe_allow_html=True)
    kind = st.selectbox("異動服務種類", ["暫停服務", "關閉服務"])
    df = qdf("SELECT * FROM reason_param WHERE action_kind=? ORDER BY sort_order, id", (kind,))
    st.dataframe(df, use_container_width=True, hide_index=True)
    with st.form("reason_form"):
        c1, c2, c3 = st.columns(3)
        with c1:
            reason_text = st.text_input("reason_text")
        with c2:
            sort_order = st.number_input("sort_order", min_value=0, step=1, value=1)
        with c3:
            is_active = st.selectbox("is_active", [1, 0], format_func=lambda x: "啟用" if x == 1 else "停用")
        ok = st.form_submit_button("新增")
    if ok and reason_text:
        exec_sql(
            """
            INSERT INTO reason_param (action_kind, reason_text, sort_order, is_active)
            VALUES (?, ?, ?, ?)
            """,
            (kind, reason_text, int(sort_order), is_active),
        )
        st.success("已新增")

def page_schedule_admin() -> None:
    st.markdown('<div class="page-title">維護排程</div>', unsafe_allow_html=True)
    df = qdf(
        """
        SELECT s.id, s.schedule_no, s.mail_item, s.send_at, s.reply_deadline, s.service_effective_date, s.urgent_flag, s.status,
               t.template_name, g.group_name
        FROM mail_schedule s
        JOIN mail_template t ON t.id = s.template_id
        JOIN recipient_group g ON g.id = s.group_id
        ORDER BY s.created_at DESC
        """
    )
    st.dataframe(df, use_container_width=True, hide_index=True)
    with st.form("new_schedule_form"):
        c1, c2, c3 = st.columns(3)
        with c1:
            schedule_no = st.text_input("schedule_no", value=f"SCH-{date.today().strftime('%Y%m%d')}-001")
            mail_item = st.selectbox(
                "mail_item",
                [
                    "預排開啟停車服務通知",
                    "已完工未開啟停車服務案場通知",
                    "停車服務開啟通知(內部)",
                    "停車服務開啟通知(外部)",
                    "暫停服務通知",
                    "恢復服務通知",
                    "關閉服務通知(內部)",
                    "關閉服務通知(外部)",
                ],
            )
        with c2:
            template_name = st.selectbox("template_name", qdf("SELECT template_name FROM mail_template ORDER BY template_name")["template_name"].tolist())
            group_name = st.selectbox("group_name", qdf("SELECT group_name FROM recipient_group ORDER BY group_name")["group_name"].tolist())
        with c3:
            urgent_flag = st.checkbox("緊急通知")
            created_by = st.text_input("created_by", value="admin")
        send_at = st.datetime_input("send_at", value=datetime.now() + timedelta(minutes=10))
        reply_deadline = st.date_input("reply_deadline", value=date.today() + timedelta(days=3))
        service_effective_date = st.date_input("service_effective_date", value=date.today())
        ok = st.form_submit_button("建立排程")
    if ok:
        template_id = int(qdf("SELECT id FROM mail_template WHERE template_name=?", (template_name,)).iloc[0]["id"])
        group_id = int(qdf("SELECT id FROM recipient_group WHERE group_name=?", (group_name,)).iloc[0]["id"])
        exec_sql(
            """
            INSERT INTO mail_schedule
            (mail_item, schedule_no, template_id, group_id, send_at, reply_deadline, service_effective_date, urgent_flag, status, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'draft', ?)
            ON CONFLICT(schedule_no) DO UPDATE SET
                mail_item=excluded.mail_item,
                template_id=excluded.template_id,
                group_id=excluded.group_id,
                send_at=excluded.send_at,
                reply_deadline=excluded.reply_deadline,
                service_effective_date=excluded.service_effective_date,
                urgent_flag=excluded.urgent_flag,
                updated_at=CURRENT_TIMESTAMP
            """,
            (
                mail_item,
                schedule_no,
                template_id,
                group_id,
                send_at.strftime("%Y-%m-%d %H:%M:%S"),
                reply_deadline.strftime("%Y-%m-%d"),
                service_effective_date.strftime("%Y-%m-%d"),
                1 if urgent_flag else 0,
                created_by,
            ),
        )
        st.success("排程已建立")

def page_send_log() -> None:
    st.markdown('<div class="page-title">發送紀錄</div>', unsafe_allow_html=True)
    df = qdf(
        """
        SELECT l.id, l.action_type, l.send_status, l.sent_at, l.mail_subject, l.created_at,
               s.schedule_no, s.mail_item
        FROM send_log l
        JOIN mail_schedule s ON s.id = l.schedule_id
        ORDER BY l.created_at DESC
        """
    )
    st.dataframe(df, use_container_width=True, hide_index=True)

def _parking_text_series(df: pd.DataFrame, col: str) -> pd.Series:
    if col not in df.columns:
        return pd.Series([""] * len(df), index=df.index, dtype=str)
    return df[col].fillna("").astype(str).str.strip()

def _parking_number_series(df: pd.DataFrame, col: str) -> pd.Series:
    if col not in df.columns:
        return pd.Series([0] * len(df), index=df.index, dtype=float)
    return pd.to_numeric(df[col], errors="coerce").fillna(0)

def _parking_date_series(df: pd.DataFrame, col: str) -> pd.Series:
    if col not in df.columns:
        return pd.Series(pd.NaT, index=df.index)
    return pd.to_datetime(df[col], errors="coerce")

def _prepare_parking_service_lots(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in ["經銷商代碼", "業者名稱", "新業者", "AO", "服務據點代碼", "服務據點名稱", "案場類型", "停管設備", "維運站", "部門區域", "RBSO", "停車場案場分級", "問題歸類", "問題原因", "問題反應", "關閉原因", "承接業者", "服務延續狀態"]:
        if col not in out.columns:
            out[col] = ""
        out[col] = out[col].fillna("").astype(str).str.strip()
    for col in ["大車", "小車", "機車"]:
        out[col] = _parking_number_series(out, col)
    out["案場啟用日_dt"] = _parking_date_series(out, "案場啟用日")
    out["案場關閉日_dt"] = _parking_date_series(out, "案場關閉日")
    out["服務延續開啟日期_dt"] = _parking_date_series(out, "服務延續開啟日期")
    out["營運狀態"] = out["案場關閉日_dt"].apply(lambda x: "已關閉" if pd.notna(x) else "營運中")
    out["啟用月份"] = out["案場啟用日_dt"].dt.to_period("M").astype(str).replace("NaT", "未設定")
    out["啟用年度"] = out["案場啟用日_dt"].dt.year.astype("Int64").astype(str).replace("<NA>", "未設定")
    return out

def _parking_bar_chart(df: pd.DataFrame, x_col: str, y_col: str, color: str = "#0B5FAE", height: int = 300) -> go.Figure:
    fig = px.bar(df, x=x_col, y=y_col, orientation="h", text=y_col)
    fig.update_traces(marker_color=color, textposition="outside", cliponaxis=False)
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=30, t=10, b=10),
        xaxis_title="",
        yaxis_title="",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(size=12, color="#334155"),
        showlegend=False,
    )
    fig.update_xaxes(showgrid=True, gridcolor="#e5e7eb")
    fig.update_yaxes(categoryorder="total ascending")
    return fig

def page_offline_parking_analysis() -> None:
    st.markdown('<div class="page-title">路外停車案場營運儀表板</div>', unsafe_allow_html=True)
    st.caption("上下線管理 / 路外停車案場分析表")

    if not table_exists("parking_service_lots"):
        st.info("目前資料庫中無停車案場數據，請先前往「停車服務案場匯入」上傳 Excel 檔案。")
        return

    df = _prepare_parking_service_lots(qdf("SELECT * FROM parking_service_lots"))
    if df.empty:
        st.info("目前資料庫中無停車案場數據，請先前往「停車服務案場匯入」上傳 Excel 檔案。")
        return

    st.markdown(
        """
        <style>
        .ops-toolbar{
            background:#ffffff;
            border:1px solid #d8e0ea;
            border-radius:8px;
            padding:0.85rem 1rem;
            margin:0.6rem 0 1rem 0;
        }
        .ops-kpi{
            background:#ffffff;
            border:1px solid #d8e0ea;
            border-radius:8px;
            padding:0.9rem 1rem;
            min-height:106px;
            box-shadow:0 1px 2px rgba(15,23,42,0.04);
            border-top:4px solid #0B5FAE;
        }
        .ops-kpi.green{border-top-color:#10B981;}
        .ops-kpi.amber{border-top-color:#F59E0B;}
        .ops-kpi.red{border-top-color:#EF4444;}
        .ops-kpi-label{font-size:0.78rem;color:#64748b;font-weight:800;}
        .ops-kpi-value{font-size:2rem;color:#0f172a;font-weight:900;line-height:1.1;margin-top:0.3rem;}
        .ops-kpi-sub{font-size:0.76rem;color:#94a3b8;margin-top:0.25rem;}
        .ops-panel{
            background:#ffffff;
            border:1px solid #d8e0ea;
            border-radius:8px;
            padding:1rem;
            margin-bottom:1rem;
            box-shadow:0 1px 2px rgba(15,23,42,0.04);
        }
        .ops-panel-title{font-weight:900;color:#0f172a;margin-bottom:0.2rem;}
        .ops-panel-sub{font-size:0.78rem;color:#64748b;margin-bottom:0.7rem;}
        .ops-area-card{
            background:#ffffff;
            border:1px solid #d8e0ea;
            border-radius:8px;
            padding:0.8rem;
            min-height:150px;
            margin-bottom:0.75rem;
        }
        .ops-area-name{font-size:0.82rem;color:#0f172a;font-weight:900;}
        .ops-area-value{font-size:1.55rem;color:#0B5FAE;font-weight:900;line-height:1.15;margin-top:0.25rem;}
        .ops-mini-row{display:flex;align-items:center;gap:0.45rem;margin-top:0.45rem;font-size:0.72rem;color:#64748b;}
        .ops-mini-track{height:4px;background:#e5e7eb;border-radius:999px;flex:1;overflow:hidden;}
        .ops-mini-fill{height:100%;border-radius:999px;background:#0B5FAE;}
        .ops-dark{
            background:#101722;
            border:1px solid #1f2937;
            border-radius:10px;
            padding:1rem;
            margin:1rem 0;
        }
        .ops-dark .ops-panel-title{color:#f8fafc;}
        .ops-dark .ops-panel-sub{color:#94a3b8;}
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.container():
        st.markdown('<div class="ops-toolbar">', unsafe_allow_html=True)
        f1, f2, f3, f4 = st.columns([1, 1, 1, 1.6])
        with f1:
            region = st.selectbox("區域", ["全部"] + sorted([v for v in df["部門區域"].unique().tolist() if v]), key="parking_dash_region")
        with f2:
            equipment = st.selectbox("停管設備", ["全部"] + sorted([v for v in df["停管設備"].unique().tolist() if v]), key="parking_dash_equipment")
        with f3:
            status = st.selectbox("營運狀態", ["全部", "營運中", "已關閉"], key="parking_dash_status")
        with f4:
            keyword = st.text_input("關鍵字", "", placeholder="搜尋服務據點、業者、AO、經銷商代碼", key="parking_dash_keyword")
        st.markdown('</div>', unsafe_allow_html=True)

    fdf = df.copy()
    if region != "全部":
        fdf = fdf[fdf["部門區域"] == region].copy()
    if equipment != "全部":
        fdf = fdf[fdf["停管設備"] == equipment].copy()
    if status != "全部":
        fdf = fdf[fdf["營運狀態"] == status].copy()
    if keyword.strip():
        k = keyword.strip()
        mask = pd.Series(False, index=fdf.index)
        for col in ["服務據點代碼", "服務據點名稱", "業者名稱", "AO", "經銷商代碼"]:
            mask = mask | fdf[col].astype(str).str.contains(k, na=False, case=False)
        fdf = fdf[mask].copy()

    if fdf.empty:
        st.warning("目前篩選條件下沒有資料。")
        return

    total_lots = len(fdf)
    active_lots = int((fdf["營運狀態"] == "營運中").sum())
    total_car = int(fdf["小車"].sum())
    total_motor = int(fdf["機車"].sum())
    closed_lots = int((fdf["營運狀態"] == "已關閉").sum())

    k1, k2, k3, k4 = st.columns(4)
    kpis = [
        (k1, "總案場數", f"{total_lots:,}", "目前篩選範圍", ""),
        (k2, "營運中案場", f"{active_lots:,}", f"關閉 {closed_lots:,} 場", "green"),
        (k3, "小車格位", f"{total_car:,}", "小車欄位加總", "amber"),
        (k4, "機車格位", f"{total_motor:,}", "機車欄位加總", "red"),
    ]
    for col, label, value, sub, klass in kpis:
        with col:
            st.markdown(
                f"""
                <div class="ops-kpi {klass}">
                    <div class="ops-kpi-label">{label}</div>
                    <div class="ops-kpi-value">{value}</div>
                    <div class="ops-kpi-sub">{sub}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    left, right = st.columns(2)
    with left:
        st.markdown('<div class="ops-panel"><div class="ops-panel-title">案場區域分布</div><div class="ops-panel-sub">依部門區域統計案場數</div>', unsafe_allow_html=True)
        region_df = fdf["部門區域"].replace("", "未設定").value_counts().reset_index()
        region_df.columns = ["部門區域", "案場數"]
        st.plotly_chart(_parking_bar_chart(region_df, "案場數", "部門區域", "#0B5FAE", 320), use_container_width=True, config={"displaylogo": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="ops-panel"><div class="ops-panel-title">停管設備分布</div><div class="ops-panel-sub">依設備型態統計案場數</div>', unsafe_allow_html=True)
        equip_df = fdf["停管設備"].replace("", "未設定").value_counts().head(10).reset_index()
        equip_df.columns = ["停管設備", "案場數"]
        st.plotly_chart(_parking_bar_chart(equip_df, "案場數", "停管設備", "#F59E0B", 320), use_container_width=True, config={"displaylogo": False})
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="ops-panel"><div class="ops-panel-title">區域營運狀態卡</div><div class="ops-panel-sub">每區案場數、車格與營運比例</div>', unsafe_allow_html=True)
    area_summary = (
        fdf.assign(active=(fdf["營運狀態"] == "營運中").astype(int))
        .groupby("部門區域", dropna=False)
        .agg(案場數=("服務據點代碼", "count"), 營運中=("active", "sum"), 小車=("小車", "sum"), 機車=("機車", "sum"))
        .reset_index()
        .replace({"部門區域": {"": "未設定"}})
        .sort_values("案場數", ascending=False)
        .head(6)
    )
    area_cols = st.columns(3)
    max_area = float(area_summary["案場數"].max()) or 1.0
    for idx, (_, row) in enumerate(area_summary.iterrows()):
        active_pct = (float(row["營運中"]) / float(row["案場數"]) * 100) if row["案場數"] else 0
        width = max(4, min(100, float(row["案場數"]) / max_area * 100))
        with area_cols[idx % 3]:
            st.markdown(
                f"""
                <div class="ops-area-card">
                    <div class="ops-area-name">{row['部門區域']}</div>
                    <div class="ops-area-value">{int(row['案場數']):,}</div>
                    <div class="ops-kpi-sub">營運中 {int(row['營運中']):,} / {active_pct:.1f}%</div>
                    <div class="ops-mini-row"><span>案場量</span><div class="ops-mini-track"><div class="ops-mini-fill" style="width:{width:.0f}%"></div></div></div>
                    <div class="ops-mini-row"><span>小車 {int(row['小車']):,}</span><span>機車 {int(row['機車']):,}</span></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)

    monthly = fdf[fdf["啟用月份"] != "未設定"].groupby("啟用月份").size().reset_index(name="新增案場數").sort_values("啟用月份").tail(18)
    st.markdown('<div class="ops-dark"><div class="ops-panel-title">每月案場啟用趨勢</div><div class="ops-panel-sub">依案場啟用日統計新增案場數</div>', unsafe_allow_html=True)
    if monthly.empty:
        st.info("目前沒有可用的案場啟用日。")
    else:
        fig_month = px.bar(monthly, x="啟用月份", y="新增案場數", text="新增案場數")
        fig_month.update_traces(marker_color="#F59E0B", textposition="outside")
        fig_month.update_layout(height=360, margin=dict(l=10, r=10, t=10, b=20), paper_bgcolor="#101722", plot_bgcolor="#101722", font=dict(color="#E5E7EB"), xaxis_title="", yaxis_title="")
        fig_month.update_xaxes(showgrid=False)
        fig_month.update_yaxes(showgrid=True, gridcolor="#243244")
        st.plotly_chart(fig_month, use_container_width=True, config={"displaylogo": False})
    st.markdown("</div>", unsafe_allow_html=True)

    bottom_left, bottom_right = st.columns(2)
    with bottom_left:
        st.markdown('<div class="ops-panel"><div class="ops-panel-title">問題反應與啟用趨勢</div><div class="ops-panel-sub">每月啟用數與問題件數對照</div>', unsafe_allow_html=True)
        issue_month = fdf[fdf["啟用月份"] != "未設定"].copy()
        issue_month["問題件數"] = issue_month["問題歸類"].astype(str).str.strip().ne("").astype(int)
        trend = issue_month.groupby("啟用月份").agg(新增案場數=("服務據點代碼", "count"), 問題件數=("問題件數", "sum")).reset_index().sort_values("啟用月份").tail(18)
        if trend.empty:
            st.info("目前沒有趨勢資料。")
        else:
            fig_trend = go.Figure()
            fig_trend.add_trace(go.Scatter(x=trend["啟用月份"], y=trend["新增案場數"], mode="lines+markers", name="新增案場數", line=dict(color="#0B5FAE", width=3)))
            fig_trend.add_trace(go.Scatter(x=trend["啟用月份"], y=trend["問題件數"], mode="lines+markers", name="問題件數", line=dict(color="#F59E0B", width=3)))
            fig_trend.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=20), hovermode="x unified", legend=dict(orientation="h", y=-0.2), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            fig_trend.update_yaxes(showgrid=True, gridcolor="#e5e7eb")
            st.plotly_chart(fig_trend, use_container_width=True, config={"displaylogo": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with bottom_right:
        st.markdown('<div class="ops-panel"><div class="ops-panel-title">AO 案場管理數</div><div class="ops-panel-sub">前 10 名 AO 負責案場數</div>', unsafe_allow_html=True)
        ao_df = fdf["AO"].replace("", "未設定").value_counts().head(10).reset_index()
        ao_df.columns = ["AO", "案場數"]
        st.plotly_chart(_parking_bar_chart(ao_df, "案場數", "AO", "#F59E0B", 320), use_container_width=True, config={"displaylogo": False})
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="ops-panel"><div class="ops-panel-title">案場明細</div><div class="ops-panel-sub">依目前篩選條件顯示前 300 筆</div>', unsafe_allow_html=True)
    view_cols = ["經銷商代碼", "業者名稱", "AO", "服務據點代碼", "服務據點名稱", "案場類型", "停管設備", "維運站", "部門區域", "RBSO", "小車", "機車", "營運狀態", "案場啟用日", "案場關閉日", "問題歸類", "關閉原因"]
    view_cols = [c for c in view_cols if c in fdf.columns]
    st.dataframe(fdf[view_cols].head(300), use_container_width=True, hide_index=True, height=360)
    st.markdown("</div>", unsafe_allow_html=True)

    end_left, end_right = st.columns(2)
    with end_left:
        st.markdown('<div class="ops-panel"><div class="ops-panel-title">問題類型統計</div><div class="ops-panel-sub">依問題歸類統計</div>', unsafe_allow_html=True)
        issue_df = fdf["問題歸類"].replace("", "未設定").value_counts().head(8).reset_index()
        issue_df.columns = ["問題歸類", "案場數"]
        st.plotly_chart(_parking_bar_chart(issue_df, "案場數", "問題歸類", "#0B5FAE", 260), use_container_width=True, config={"displaylogo": False})
        st.markdown("</div>", unsafe_allow_html=True)
    with end_right:
        st.markdown('<div class="ops-panel"><div class="ops-panel-title">服務延續狀態</div><div class="ops-panel-sub">依服務延續狀態統計</div>', unsafe_allow_html=True)
        cont_df = fdf["服務延續狀態"].replace("", "未設定").value_counts().head(8).reset_index()
        cont_df.columns = ["服務延續狀態", "案場數"]
        st.plotly_chart(_parking_bar_chart(cont_df, "案場數", "服務延續狀態", "#10B981", 260), use_container_width=True, config={"displaylogo": False})
        st.markdown("</div>", unsafe_allow_html=True)

def page_offline_parking_query() -> None:
    st.markdown('<div class="page-title">路外停車查詢</div>', unsafe_allow_html=True)
    if not table_exists("parking_service_lots"):
        st.info("目前資料庫中無數據可供查詢。")
        return

    df = _prepare_parking_service_lots(qdf("SELECT * FROM parking_service_lots"))
    if df.empty:
        st.info("目前資料庫中無數據可供查詢。")
        return

    c1, c2, c3, c4 = st.columns([1.4, 1, 1, 1])
    with c1:
        search_kw = st.text_input("輸入案場名稱、代碼、業者或 AO 關鍵字搜尋", "")
    with c2:
        region = st.selectbox("區域", ["全部"] + sorted([v for v in df["部門區域"].unique().tolist() if v]), key="parking_query_region")
    with c3:
        equipment = st.selectbox("停管設備", ["全部"] + sorted([v for v in df["停管設備"].unique().tolist() if v]), key="parking_query_equipment")
    with c4:
        status = st.selectbox("營運狀態", ["全部", "營運中", "已關閉"], key="parking_query_status")

    fdf = df.copy()
    if region != "全部":
        fdf = fdf[fdf["部門區域"] == region].copy()
    if equipment != "全部":
        fdf = fdf[fdf["停管設備"] == equipment].copy()
    if status != "全部":
        fdf = fdf[fdf["營運狀態"] == status].copy()
    if search_kw.strip():
        k = search_kw.strip()
        mask = pd.Series(False, index=fdf.index)
        for col in ["服務據點名稱", "服務據點代碼", "業者名稱", "AO", "經銷商代碼"]:
            mask = mask | fdf[col].astype(str).str.contains(k, na=False, case=False)
        fdf = fdf[mask].copy()

    st.caption(f"查詢結果：{len(fdf):,} 筆")
    view_cols = ["經銷商代碼", "業者名稱", "新業者", "AO", "服務據點代碼", "服務據點名稱", "案場類型", "停管設備", "維運站", "部門區域", "RBSO", "大車", "小車", "機車", "停車場案場分級", "營運狀態", "案場啟用日", "案場關閉日", "關閉原因", "服務延續狀態", "服務延續開啟日期"]
    view_cols = [c for c in view_cols if c in fdf.columns]
    st.dataframe(fdf[view_cols], use_container_width=True, hide_index=True, height=620)

def page_sql() -> None:
    st.markdown('<div class="page-title">SQL 設計</div>', unsafe_allow_html=True)
    st.code(DDL, language="sql")

def main() -> None:
    init_db()
    current_p = sidebar()

    if current_p == "上下線:路外停車案場分析表":
        page_offline_parking_analysis()

    elif current_p == "上下線:路外停車查詢":
        page_offline_parking_query()

    elif current_p == "上下線:停車服務案場匯入":
        render_offline_parking_import()

    # --- 2. 服務費管理 ---
    elif current_p == "服務費:儀表板":
        page_service_fee_dashboard()
    elif current_p == "服務費:業者查詢":
        page_operator_lookup()
    elif current_p == "服務費:服務費匯入":
        page_service_fee_import()

    # --- 3. 合約管理 ---
    elif current_p == "合約:儀表板":
        page_contract_dashboard()
    elif current_p == "合約:合約查詢":
        page_contract_query()
    elif current_p == "合約:合約明細匯入":
        page_contract_import()

    # --- 4. 停車服務通知 ---
    elif current_p == "總覽":
        page_overview()
    elif current_p == "資料匯入":
        page_data_import()
    elif current_p == "信件預覽":
        page_mail_preview()

    # --- 5. 維護專區 ---
    elif current_p == "維護主檔":
        page_master()
    elif current_p == "維護參數":
        page_params()
    elif current_p == "維護排程":
        page_schedule_admin()

    # --- 6. 系統管理 ---
    elif current_p == "發送紀錄":
        page_send_log()
    elif current_p == "SQL 設計":
        page_sql()
    elif current_p == "業者名單匯入":
        page_dealer_master_import()

    # --- 預設安全首頁 ---
    else:
        page_overview()

import json
import sqlite3
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd
import plotly.express as px
import streamlit as st

CONTRACT_APP_TITLE = "合約管理 Dashboard MVP"
CONTRACT_DB_PATH = APP_DIR / "contracts_mvp.db"

# Excel template columns from the uploaded sample, plus one optional field for dashboard use.
CONTRACT_TEMPLATE_COLUMNS = [
    "總公司編號",
    "總公司名稱",
    "統一編號",
    "負責人",
    "資本額",
    "組織種類",
    "AO代表",
    "區域",
    "所屬集團",
    "簽約對象",
    "合約類型",
    "合約名稱",
    "合約編號",
    "是否為公版合約",
    "公版合約版次",
    "合約簽訂狀態",
]
CONTRACT_OPTIONAL_COLUMNS = ["合約狀態"]
CONTRACT_ALL_COLUMNS = CONTRACT_TEMPLATE_COLUMNS + CONTRACT_OPTIONAL_COLUMNS

CONTRACT_STATUS_OPTIONS = ["", "草稿", "審核中", "已簽約", "已失效", "合約完成", "內部用印", "合約產製"]
CONTRACT_SIGN_STATUS_OPTIONS = ["", "草稿", "審核中", "內部用印", "合約產製", "合約完成", "已歸檔"]
CONTRACT_YES_NO_OPTIONS = ["", "是", "否"]

# -----------------------------
# Utility
# -----------------------------
def contract_now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def contract_clean_text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and pd.isna(value):
        return ""
    if pd.isna(value) if hasattr(pd, "isna") else False:
        return ""
    return str(value).strip()

def contract_normalize_key(value) -> str:
    return contract_clean_text(value).replace(" ", "").lower()

def contract_to_json_compatible(value):
    if isinstance(value, dict):
        return {k: contract_to_json_compatible(v) for k, v in value.items()}
    if isinstance(value, list):
        return [contract_to_json_compatible(v) for v in value]
    if pd.isna(value) if hasattr(pd, "isna") else False:
        return None
    if value == "":
        return ""
    return value

def contract_record_to_dict(row: sqlite3.Row) -> Dict[str, str]:
    d = dict(row)
    for key in ["id", "created_at", "updated_at"]:
        if key in d and d[key] is None:
            d[key] = ""
    return d

# -----------------------------
# Database
# -----------------------------
def contract_get_conn():
    conn = sqlite3.connect(CONTRACT_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def contract_init_db():
    with contract_get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS contracts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                總公司編號 TEXT,
                總公司名稱 TEXT,
                統一編號 TEXT,
                負責人 TEXT,
                資本額 TEXT,
                組織種類 TEXT,
                AO代表 TEXT,
                區域 TEXT,
                所屬集團 TEXT,
                簽約對象 TEXT,
                合約類型 TEXT,
                合約名稱 TEXT,
                合約編號 TEXT,
                是否為公版合約 TEXT,
                公版合約版次 TEXT,
                合約簽訂狀態 TEXT,
                合約狀態 TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                created_by TEXT,
                updated_by TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS import_batches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT,
                total_rows INTEGER,
                inserted_rows INTEGER,
                updated_rows INTEGER,
                failed_rows INTEGER,
                imported_at TEXT NOT NULL,
                imported_by TEXT,
                message TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                page_name TEXT NOT NULL,
                action_type TEXT NOT NULL,
                record_id TEXT,
                before_json TEXT,
                after_json TEXT,
                created_at TEXT NOT NULL,
                created_by TEXT
            )
            """
        )

def contract_ensure_columns_exist(conn: sqlite3.Connection):
    # Lightweight migration for older DBs
    cur = conn.execute("PRAGMA table_info(contracts)")
    existing = {row[1] for row in cur.fetchall()}
    extra_cols = [c for c in CONTRACT_ALL_COLUMNS if c not in existing]
    for col in extra_cols:
        conn.execute(f'ALTER TABLE contracts ADD COLUMN "{col}" TEXT')
    cur = conn.execute("PRAGMA table_info(import_batches)")
    if "message" not in {row[1] for row in cur.fetchall()}:
        conn.execute("ALTER TABLE import_batches ADD COLUMN message TEXT")

def contract_log_audit(page_name: str, action_type: str, record_id: Optional[str], before: Optional[dict], after: Optional[dict], user: str):
    with contract_get_conn() as conn:
        contract_log_audit_conn(conn, page_name, action_type, record_id, before, after, user)

def contract_log_audit_conn(
    conn: sqlite3.Connection,
    page_name: str,
    action_type: str,
    record_id: Optional[str],
    before: Optional[dict],
    after: Optional[dict],
    user: str,
):
    conn.execute(
        """
        INSERT INTO audit_logs (page_name, action_type, record_id, before_json, after_json, created_at, created_by)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            page_name,
            action_type,
            str(record_id) if record_id is not None else "",
            json.dumps(contract_to_json_compatible(before), ensure_ascii=False),
            json.dumps(contract_to_json_compatible(after), ensure_ascii=False),
            contract_now_str(),
            user,
        ),
    )

def contract_fetch_contracts_df() -> pd.DataFrame:
    with contract_get_conn() as conn:
        contract_ensure_columns_exist(conn)
        df = pd.read_sql_query("SELECT * FROM contracts ORDER BY id DESC", conn)
    if df.empty:
        return df
    for col in CONTRACT_ALL_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    for col in ["created_at", "updated_at", "created_by", "updated_by"]:
        if col not in df.columns:
            df[col] = ""
    return df

def contract_fetch_logs_df(limit: int = 200) -> pd.DataFrame:
    with contract_get_conn() as conn:
        contract_ensure_columns_exist(conn)
        df = pd.read_sql_query(
            "SELECT * FROM audit_logs ORDER BY id DESC LIMIT ?",
            conn,
            params=(limit,),
        )
    return df

def contract_fetch_batches_df(limit: int = 50) -> pd.DataFrame:
    with contract_get_conn() as conn:
        contract_ensure_columns_exist(conn)
        df = pd.read_sql_query(
            "SELECT * FROM import_batches ORDER BY id DESC LIMIT ?",
            conn,
            params=(limit,),
        )
    return df

def contract_get_contract_by_id(contract_id: int) -> Optional[dict]:
    with contract_get_conn() as conn:
        return contract_get_contract_by_id_conn(conn, contract_id)

def contract_get_contract_by_id_conn(conn: sqlite3.Connection, contract_id: int) -> Optional[dict]:
    cur = conn.execute("SELECT * FROM contracts WHERE id = ?", (contract_id,))
    row = cur.fetchone()
    return contract_record_to_dict(row) if row else None

def contract_find_existing_contract_id(row: Dict[str, str]) -> Optional[int]:
    """
    Use contract number first; otherwise fall back to a composite key.
    """
    df = contract_fetch_contracts_df()
    if df.empty:
        return None

    contract_no = contract_normalize_key(row.get("合約編號"))
    if contract_no:
        mask = df["合約編號"].fillna("").astype(str).map(contract_normalize_key) == contract_no
        if mask.any():
            return int(df.loc[mask, "id"].iloc[0])

    composite_cols = ["總公司編號", "合約名稱", "合約類型", "簽約對象"]
    candidate = tuple(contract_normalize_key(row.get(c, "")) for c in composite_cols)
    if any(candidate):
        def same_composite(series_row):
            return tuple(contract_normalize_key(series_row.get(c, "")) for c in composite_cols) == candidate

        for _, r in df.iterrows():
            if same_composite(r):
                return int(r["id"])
    return None

def contract_upsert_contract(row: Dict[str, str], user: str, page_name: str, force_insert: bool = False) -> Tuple[str, int]:
    """
    Returns (action, record_id). action is 'insert' or 'update'.
    """
    clean_row = {col: contract_clean_text(row.get(col, "")) for col in CONTRACT_ALL_COLUMNS}
    clean_row["updated_at"] = contract_now_str()
    clean_row["updated_by"] = user
    existing_id = None if force_insert else contract_find_existing_contract_id(clean_row)

    with contract_get_conn() as conn:
        contract_ensure_columns_exist(conn)

        if existing_id:
            before = contract_get_contract_by_id_conn(conn, existing_id)
            set_clause = ", ".join([f'"{col}" = ?' for col in CONTRACT_ALL_COLUMNS] + ['updated_at = ?', 'updated_by = ?'])
            params = [clean_row[col] for col in CONTRACT_ALL_COLUMNS] + [clean_row["updated_at"], clean_row["updated_by"], existing_id]
            conn.execute(f"UPDATE contracts SET {set_clause} WHERE id = ?", params)
            after = contract_get_contract_by_id_conn(conn, existing_id)
            contract_log_audit_conn(conn, page_name, "UPDATE", existing_id, before, after, user)
            return "update", existing_id

        clean_row["created_at"] = contract_now_str()
        clean_row["created_by"] = user
        cols = list(CONTRACT_ALL_COLUMNS) + ["created_at", "updated_at", "created_by", "updated_by"]
        placeholders = ", ".join(["?"] * len(cols))
        col_sql = ", ".join([f'"{c}"' for c in cols])
        params = [clean_row[c] for c in CONTRACT_ALL_COLUMNS] + [clean_row["created_at"], clean_row["updated_at"], clean_row["created_by"], clean_row["updated_by"]]
        cur = conn.execute(f"INSERT INTO contracts ({col_sql}) VALUES ({placeholders})", params)
        new_id = cur.lastrowid
        after = contract_get_contract_by_id_conn(conn, new_id)
        contract_log_audit_conn(conn, page_name, "INSERT", new_id, None, after, user)
        return "insert", new_id

def contract_delete_contract(contract_id: int, user: str, page_name: str):
    with contract_get_conn() as conn:
        before = contract_get_contract_by_id_conn(conn, contract_id)
        if not before:
            return False
        conn.execute("DELETE FROM contracts WHERE id = ?", (contract_id,))
        contract_log_audit_conn(conn, page_name, "DELETE", contract_id, before, None, user)
        return True

# -----------------------------
# Excel import/export
# -----------------------------
def contract_read_excel_to_df(uploaded_file) -> pd.DataFrame:
    file_bytes = uploaded_file.getvalue()
    xls = pd.ExcelFile(BytesIO(file_bytes))
    last_df = pd.DataFrame()
    for sheet in xls.sheet_names:
        try:
            df = pd.read_excel(BytesIO(file_bytes), sheet_name=sheet, dtype=str)
            df = df.dropna(how="all")
            if not df.empty:
                last_df = df
                break
        except Exception:
            continue
    if last_df.empty:
        return last_df
    last_df.columns = [str(c).strip() for c in last_df.columns]
    return last_df

def contract_align_import_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    for col in CONTRACT_ALL_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    df = df[CONTRACT_ALL_COLUMNS]
    for col in CONTRACT_ALL_COLUMNS:
        df[col] = df[col].fillna("").astype(str).map(lambda x: x.strip())
    return df

def contract_export_contracts_to_excel(df: pd.DataFrame) -> bytes:
    export_df = df.copy()
    for col in CONTRACT_ALL_COLUMNS:
        if col not in export_df.columns:
            export_df[col] = ""
    export_df = export_df[CONTRACT_ALL_COLUMNS + [c for c in export_df.columns if c not in CONTRACT_ALL_COLUMNS and c not in ["created_at", "updated_at", "created_by", "updated_by"]]]
    bio = BytesIO()
    with pd.ExcelWriter(bio, engine="openpyxl") as writer:
        export_df.to_excel(writer, index=False, sheet_name="合約明細")
    return bio.getvalue()

def contract_make_empty_template_bytes() -> bytes:
    empty_df = pd.DataFrame(columns=CONTRACT_ALL_COLUMNS)
    bio = BytesIO()
    with pd.ExcelWriter(bio, engine="openpyxl") as writer:
        empty_df.to_excel(writer, index=False, sheet_name="合約明細")
    return bio.getvalue()

# -----------------------------
# Filtering & display
# -----------------------------
def contract_apply_filters(df: pd.DataFrame, filters: Dict[str, str], keyword: str) -> pd.DataFrame:
    filtered = df.copy()
    for col, val in filters.items():
        if val and val != "全部" and col in filtered.columns:
            filtered = filtered[filtered[col].fillna("").astype(str) == val]
    if keyword:
        key = keyword.lower().strip()
        if key:
            search_cols = ["總公司編號", "總公司名稱", "AO代表", "區域", "簽約對象", "合約類型", "合約名稱", "合約編號", "合約狀態", "合約簽訂狀態"]
            mask = pd.Series(False, index=filtered.index)
            for col in search_cols:
                if col in filtered.columns:
                    mask = mask | filtered[col].fillna("").astype(str).str.lower().str.contains(key, na=False)
            filtered = filtered[mask]
    return filtered

def contract_status_counts(df: pd.DataFrame, col_name: str) -> pd.DataFrame:
    if df.empty or col_name not in df.columns:
        return pd.DataFrame({"項目": [], "數量": []})
    s = df[col_name].fillna("").astype(str).replace("", "未設定")
    out = s.value_counts().reset_index()
    out.columns = ["項目", "數量"]
    return out

def contract_unique_options(df: pd.DataFrame, col_name: str, default_options: List[str]) -> List[str]:
    values = [contract_clean_text(v) for v in df[col_name].dropna().astype(str).tolist()] if (not df.empty and col_name in df.columns) else []
    values = [v for v in values if v]
    options = ["全部"] + sorted(list(dict.fromkeys(values + default_options)))
    return options

def contract_format_view_df(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    view_cols = ["id"] + CONTRACT_ALL_COLUMNS + ["created_at", "updated_at", "created_by", "updated_by"]
    for col in view_cols:
        if col not in df.columns:
            df[col] = ""
    return df[view_cols].copy()

def contract_add_css():
    st.markdown(
        """
        <style>
        .block-container { padding-top: 1rem; }

        [data-testid="stSidebar"] {
            background: #2f4258 !important;
        }

        [data-testid="stSidebar"] * {
            color: #f8fafc !important;
        }

        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] .stMarkdown,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] div {
            color: #f8fafc !important;
        }

        [data-testid="stSidebar"] [data-baseweb="select"] > div {
            background: #ffffff !important;
            border-color: #cbd5e1 !important;
        }

        [data-testid="stSidebar"] [data-baseweb="select"] input,
        [data-testid="stSidebar"] [data-baseweb="select"] span,
        [data-testid="stSidebar"] [data-baseweb="select"] div,
        [data-testid="stSidebar"] [data-baseweb="select"] [class*="singleValue"],
        [data-testid="stSidebar"] [data-baseweb="select"] [class*="placeholder"] {
            color: #0f172a !important;
            -webkit-text-fill-color: #0f172a !important;
            opacity: 1 !important;
        }

        [data-testid="stSidebar"] .stTextInput input {
            color: #0f172a !important;
            background: #ffffff !important;
            border: 1px solid #cbd5e1 !important;
            -webkit-text-fill-color: #0f172a !important;
        }

        [data-testid="stSidebar"] .stTextInput input::placeholder {
            color: #94a3b8 !important;
            -webkit-text-fill-color: #94a3b8 !important;
        }

        .topbar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.25rem 0 0.9rem 0;
            border-bottom: 1px solid #e5e7eb;
            margin-bottom: 1rem;
        }

        .section-card {
            background: white;
            border: 1px solid #e5e7eb;
            border-radius: 12px;
            padding: 18px;
            box-shadow: 0 1px 2px rgba(0,0,0,0.04);
            margin-bottom: 16px;
        }

        .mini-card {
            background: white;
            border: 1px solid #e5e7eb;
            border-radius: 12px;
            padding: 16px;
            box-shadow: 0 1px 2px rgba(0,0,0,0.04);
        }

        .kpi-title { font-size: 0.9rem; color: #64748b; font-weight: 600; }
        .kpi-value { font-size: 1.8rem; color: #0f172a; font-weight: 800; }
        .muted { color: #64748b; }
        </style>
        """,
        unsafe_allow_html=True,
    )

def contract_selectbox_with_blank(label, options, current_value="", key=None):
    vals = options[:]
    if current_value and current_value not in vals:
        vals = [current_value] + vals
    if "" not in vals:
        vals = [""] + vals
    idx = vals.index(current_value) if current_value in vals else 0
    return st.selectbox(label, vals, index=idx, key=key)

def contract_render_record_form(defaults: Dict[str, str], form_key: str) -> Dict[str, str]:
    field_values = {}
    cols = st.columns(2)
    for i, field in enumerate(CONTRACT_ALL_COLUMNS):
        with cols[i % 2]:
            label = field
            current = contract_clean_text(defaults.get(field, ""))
            if field == "是否為公版合約":
                field_values[field] = contract_selectbox_with_blank(label, CONTRACT_YES_NO_OPTIONS, current, key=f"{form_key}_{field}")
            elif field in ["合約狀態"]:
                field_values[field] = contract_selectbox_with_blank(label, CONTRACT_STATUS_OPTIONS, current, key=f"{form_key}_{field}")
            elif field == "合約簽訂狀態":
                field_values[field] = contract_selectbox_with_blank(label, CONTRACT_SIGN_STATUS_OPTIONS, current, key=f"{form_key}_{field}")
            elif field in ["區域", "AO代表", "簽約對象", "合約類型"]:
                field_values[field] = st.text_input(label, value=current, key=f"{form_key}_{field}")
            else:
                field_values[field] = st.text_input(label, value=current, key=f"{form_key}_{field}")
    return field_values

def contract_make_dashboard(df: pd.DataFrame):
    st.subheader("儀表板")
    st.caption("Dashboard 以合約狀態、區域、AO、簽約對象、合約簽訂狀態為主。")

    total = len(df)
    not_set_status = int((df.get("合約狀態", pd.Series(dtype=str)).fillna("").astype(str).replace("", "未設定") == "未設定").sum()) if not df.empty else 0
    signed_done = int((df.get("合約簽訂狀態", pd.Series(dtype=str)).fillna("").astype(str) == "合約完成").sum()) if not df.empty else 0
    internal_sign = int((df.get("合約簽訂狀態", pd.Series(dtype=str)).fillna("").astype(str) == "內部用印").sum()) if not df.empty else 0
    in_prod = int((df.get("合約簽訂狀態", pd.Series(dtype=str)).fillna("").astype(str) == "合約產製").sum()) if not df.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    metrics = [
        ("總合約筆數", total),
        ("合約完成", signed_done),
        ("內部用印", internal_sign),
        ("合約產製", in_prod),
    ]
    for col, (label, val) in zip([c1, c2, c3, c4], metrics):
        with col:
            st.markdown(f"<div class='kpi'><div class='kpi-title'>{label}</div><div class='kpi-value'>{val:,}</div></div>", unsafe_allow_html=True)

    st.write("")
    c5, c6 = st.columns(2)

    with c5:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("#### 區域分布")
        dist = contract_status_counts(df, "區域")
        if dist.empty:
            st.info("目前沒有資料")
        else:
            fig = px.bar(dist, x="項目", y="數量", text="數量")
            fig.update_layout(height=340, margin=dict(l=0, r=0, t=10, b=0), xaxis_title="", yaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with c6:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("#### 合約簽訂狀態")
        dist = contract_status_counts(df, "合約簽訂狀態")
        if dist.empty:
            st.info("目前沒有資料")
        else:
            fig = px.pie(dist, names="項目", values="數量", hole=0.55)
            fig.update_layout(height=340, margin=dict(l=0, r=0, t=10, b=0))
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    c7, c8 = st.columns(2)
    with c7:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("#### AO 代表")
        dist = contract_status_counts(df, "AO代表")
        if dist.empty:
            st.info("目前沒有資料")
        else:
            top = dist.head(10)
            fig = px.bar(top, x="項目", y="數量", text="數量")
            fig.update_layout(height=320, margin=dict(l=0, r=0, t=10, b=0), xaxis_title="", yaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with c8:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("#### 簽約對象")
        dist = contract_status_counts(df, "簽約對象")
        if dist.empty:
            st.info("目前沒有資料")
        else:
            top = dist.head(10)
            fig = px.bar(top, x="項目", y="數量", text="數量")
            fig.update_layout(height=320, margin=dict(l=0, r=0, t=10, b=0), xaxis_title="", yaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown("#### 最近 20 筆資料")
    st.dataframe(contract_format_view_df(df).head(20), use_container_width=True, hide_index=True)
    st.markdown("</div>", unsafe_allow_html=True)

def contract_render_manage_page(df: pd.DataFrame, user: str):
    st.subheader("新增 / 編輯")
    st.caption("第一版先用表單直接新增或修改，之後可再改成更完整的行內編輯。")

    if df.empty:
        st.info("目前沒有資料，請先新增第一筆。")
        target_id = None
        defaults = {c: "" for c in CONTRACT_ALL_COLUMNS}
    else:
        options = df[["id", "總公司名稱", "合約名稱", "合約編號", "區域", "合約簽訂狀態"]].fillna("").astype(str)
        options["display"] = options.apply(
            lambda r: f'#{r["id"]}｜{r["總公司名稱"]}｜{r["合約名稱"]}｜{r["合約編號"]}｜{r["區域"]}｜{r["合約簽訂狀態"]}',
            axis=1,
        )
        display_list = options["display"].tolist()
        display_list = ["<新增一筆>"] + display_list
        chosen = st.selectbox("選擇要編輯的資料", display_list, index=0)
        if chosen == "<新增一筆>":
            target_id = None
            defaults = {c: "" for c in CONTRACT_ALL_COLUMNS}
        else:
            target_id = int(options.loc[options["display"] == chosen, "id"].iloc[0])
            defaults = contract_get_contract_by_id(target_id) or {c: "" for c in CONTRACT_ALL_COLUMNS}

    with st.form("contract_form", clear_on_submit=False):
        mode = "new" if target_id is None else f"edit_{target_id}"
        values = contract_render_record_form(defaults, form_key=mode)
        submitted = st.form_submit_button("儲存")

    if submitted:
        action, record_id = contract_upsert_contract(values, user=user, page_name="新增/編輯")
        st.success(f"已{ '新增' if action == 'insert' else '更新' }成功，記錄 ID：{record_id}")
        st.rerun()

    if target_id is not None:
        st.divider()
        if st.button("刪除這筆資料", type="secondary"):
            if contract_delete_contract(target_id, user=user, page_name="新增/編輯"):
                st.success(f"已刪除 ID：{target_id}")
                st.rerun()
            else:
                st.error("刪除失敗，找不到資料。")

def contract_render_import_export_page(user: str):
    st.subheader("匯入 / 匯出")
    st.caption("Excel 只作為匯入與匯出格式，底層資料存放在 SQLite。")

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("#### 匯入 Excel")
        uploaded = st.file_uploader("上傳 Excel", type=["xlsx", "xls"], key="import_uploader")
        force_insert = st.checkbox("強制全部新增，不做覆蓋比對", value=False)
        if uploaded is not None and st.button("開始匯入", type="primary"):
            try:
                raw_df = contract_read_excel_to_df(uploaded)
                if raw_df.empty:
                    st.error("檔案裡沒有資料列。")
                else:
                    raw_df = contract_align_import_df(raw_df)
                    
                    # 批量處理：逐列驗證並收集結果
                    inserted = updated = failed = 0
                    errors = []
                    
                    with st.spinner("匯入中，請稍候..."):
                        for idx, row in raw_df.iterrows():
                            try:
                                action, _ = contract_upsert_contract(row.to_dict(), user=user, page_name="合約明細匯入", force_insert=force_insert)
                                if action == "insert":
                                    inserted += 1
                                else:
                                    updated += 1
                            except Exception as e:
                                failed += 1
                                errors.append(f"第 {idx+2} 列：{e}")
                    
                    # 記錄批次
                    with contract_get_conn() as conn:
                        conn.execute(
                            """
                            INSERT INTO import_batches (filename, total_rows, inserted_rows, updated_rows, failed_rows, imported_at, imported_by, message)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                uploaded.name,
                                int(len(raw_df)),
                                int(inserted),
                                int(updated),
                                int(failed),
                                contract_now_str(),
                                user,
                                "\n".join(errors[:20]) if errors else "OK",
                            ),
                        )
                    
                    st.success(f"匯入完成：新增 {inserted}、更新 {updated}、失敗 {failed}")
                    if errors:
                        st.warning("部分列匯入失敗，請檢查欄位格式。")
                        st.text("\n".join(errors[:10]))
                    st.rerun()
            except Exception as e:
                st.error(f"匯入失敗：{e}")

        st.markdown("#### 下載空白範本")
        st.download_button(
            "下載 Excel 範本",
            data=contract_make_empty_template_bytes(),
            file_name="合約明細表-範本_MVP.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

    with c2:
        st.markdown("#### 匯出目前資料")
        df = contract_fetch_contracts_df()
        if df.empty:
            st.info("目前沒有可匯出的資料。")
        else:
            st.write(f"目前資料筆數：{len(df):,}")
            st.download_button(
                "下載目前資料 Excel",
                data=contract_export_contracts_to_excel(df),
                file_name=f"合約明細表_匯出_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )

        st.markdown("#### 批次匯入紀錄")
        batches = contract_fetch_batches_df(20)
        if batches.empty:
            st.info("暫無批次紀錄。")
        else:
            st.dataframe(batches, use_container_width=True, hide_index=True)

def contract_render_logs_page():
    st.subheader("LOG / 稽核紀錄")
    st.caption("記錄新增、修改、刪除、匯入等異動，包含年月日時分秒。")

    logs = contract_fetch_logs_df(500)
    if logs.empty:
        st.info("目前沒有 LOG。")
        return

    c1, c2, c3 = st.columns(3)
    action = c1.selectbox("動作", ["全部"] + sorted(logs["action_type"].fillna("").astype(str).unique().tolist()))
    page_name = c2.selectbox("頁面", ["全部"] + sorted(logs["page_name"].fillna("").astype(str).unique().tolist()))
    keyword = c3.text_input("關鍵字", "")

    filtered = logs.copy()
    if action != "全部":
        filtered = filtered[filtered["action_type"].astype(str) == action]
    if page_name != "全部":
        filtered = filtered[filtered["page_name"].astype(str) == page_name]
    if keyword:
        k = keyword.lower()
        mask = (
            filtered["before_json"].fillna("").astype(str).str.lower().str.contains(k, na=False)
            | filtered["after_json"].fillna("").astype(str).str.lower().str.contains(k, na=False)
            | filtered["created_by"].fillna("").astype(str).str.lower().str.contains(k, na=False)
            | filtered["record_id"].fillna("").astype(str).str.lower().str.contains(k, na=False)
        )
        filtered = filtered[mask]

    st.write(f"顯示筆數：{len(filtered):,}")
    st.dataframe(filtered, use_container_width=True, hide_index=True)

def page_contract_dashboard() -> None:
    contract_add_css()
    contract_init_db()

    st.markdown('<div class="page-title">合約管理 - 儀表板</div>', unsafe_allow_html=True)
    st.caption("合約資料總覽與篩選。")
    
    if "contract_user_name" not in st.session_state:
        st.session_state.contract_user_name = ""

    current_df = contract_fetch_contracts_df()
    filter_row1, filter_row2, filter_row3, filter_row4, filter_row5 = st.columns(5)
    with filter_row1:
        contract_status = st.selectbox("合約狀態", contract_unique_options(current_df, "合約狀態", CONTRACT_STATUS_OPTIONS), key="contract_filter_status_dash")
    with filter_row2:
        region = st.selectbox("區域", contract_unique_options(current_df, "區域", []), key="contract_filter_region_dash")
    with filter_row3:
        ao = st.selectbox("AO代表", contract_unique_options(current_df, "AO代表", []), key="contract_filter_ao_dash")
    with filter_row4:
        sign_target = st.selectbox("簽約對象", contract_unique_options(current_df, "簽約對象", []), key="contract_filter_target_dash")
    with filter_row5:
        sign_status = st.selectbox("合約簽訂狀態", contract_unique_options(current_df, "合約簽訂狀態", CONTRACT_SIGN_STATUS_OPTIONS), key="contract_filter_sign_dash")

    keyword = st.text_input("關鍵字搜尋", "", key="contract_keyword_dash")
    filters = {
        "合約狀態": contract_status,
        "區域": region,
        "AO代表": ao,
        "簽約對象": sign_target,
        "合約簽訂狀態": sign_status,
    }
    filtered = contract_apply_filters(current_df, filters, keyword)
    contract_make_dashboard(filtered)


def page_contract_query() -> None:
    contract_add_css()
    contract_init_db()
    st.markdown('<div class="page-title">合約管理 - 合約查詢</div>', unsafe_allow_html=True)
    st.caption("查詢、瀏覽與編輯合約明細。")
    
    if "contract_user_name" not in st.session_state:
        st.session_state.contract_user_name = ""
    
    current_df = contract_fetch_contracts_df()
    contract_render_manage_page(current_df, user=st.session_state.contract_user_name)


def page_contract_import() -> None:
    contract_add_css()
    contract_init_db()
    st.markdown('<div class="page-title">合約管理 - 合約明細匯入</div>', unsafe_allow_html=True)
    st.caption("匯入或匯出合約資料表單。")
    
    if "contract_user_name" not in st.session_state:
        st.session_state.contract_user_name = ""
    
    contract_render_import_export_page(user=st.session_state.contract_user_name)

def page_contract_management() -> None:
    contract_add_css()
    contract_init_db()

    st.markdown('<div class="page-title">合約管理</div>', unsafe_allow_html=True)
    st.caption("合約資料庫、匯入匯出、新增編輯與稽核 LOG。")

    if "contract_user_name" not in st.session_state:
        st.session_state.contract_user_name = "hshen"

    top1, top2 = st.columns([1.0, 1.0])
    with top1:
        st.session_state.contract_user_name = st.text_input("操作人員", value=st.session_state.contract_user_name, key="contract_user_name_input")
    with top2:
        contract_page = st.radio(
            "功能",
            ["儀表板", "新增/編輯", "匯入/匯出", "LOG"],
            index=0,
            horizontal=True,
            key="contract_page_mode",
        )

    current_df = contract_fetch_contracts_df()

    if contract_page == "儀表板":
        filter_row1, filter_row2, filter_row3, filter_row4, filter_row5 = st.columns(5)
        with filter_row1:
            contract_status = st.selectbox("合約狀態", contract_unique_options(current_df, "合約狀態", CONTRACT_STATUS_OPTIONS), key="contract_filter_status")
        with filter_row2:
            region = st.selectbox("區域", contract_unique_options(current_df, "區域", []), key="contract_filter_region")
        with filter_row3:
            ao = st.selectbox("AO代表", contract_unique_options(current_df, "AO代表", []), key="contract_filter_ao")
        with filter_row4:
            sign_target = st.selectbox("簽約對象", contract_unique_options(current_df, "簽約對象", []), key="contract_filter_target")
        with filter_row5:
            sign_status = st.selectbox("合約簽訂狀態", contract_unique_options(current_df, "合約簽訂狀態", CONTRACT_SIGN_STATUS_OPTIONS), key="contract_filter_sign")

        keyword = st.text_input("關鍵字搜尋", "", key="contract_keyword")
        filters = {
            "合約狀態": contract_status,
            "區域": region,
            "AO代表": ao,
            "簽約對象": sign_target,
            "合約簽訂狀態": sign_status,
        }
        filtered = contract_apply_filters(current_df, filters, keyword)
        contract_make_dashboard(filtered)

    elif contract_page == "新增/編輯":
        contract_render_manage_page(current_df, user=st.session_state.contract_user_name)
    elif contract_page == "匯入/匯出":
        contract_render_import_export_page(user=st.session_state.contract_user_name)
    elif contract_page == "LOG":
        contract_render_logs_page()


if __name__ == "__main__":
    main()
