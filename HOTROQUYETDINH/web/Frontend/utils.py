import streamlit as st
import requests
import numpy as np

BACKEND_URL = "http://localhost:5000/api"

def apply_custom_style():
    st.markdown("""
    <style>
        .stApp { background-color: #F8F9FC; }
        [data-testid="collapsedControl"] { display: none; }
        section[data-testid="stSidebar"] { display: none; }
        div.stButton > button { background-color: #0D47A1 !important; color: white !important; border-radius: 8px; border: none; width: 100%; font-weight: bold; }
        div.logout-btn button, div.danger-btn button { background-color: #D32F2F !important; color: white !important; border: none !important; }
        div.order-btn button { background-color: #2E7D32 !important; color: white !important; border: none !important; }
        div.back-btn button { background-color: #1E88E5 !important; color: white !important; border: none !important; }
        input[type="number"] { background-color: #FFF9C4 !important; border: 1px solid #FBC02D !important; text-align: center; font-weight: bold; color: #333; }
        .matrix-card { background: white; padding: 0px; border-radius: 12px; border: 1px solid #e0e0e0; }
        .matrix-header { background-color: white; padding: 15px; border-radius: 12px 12px 0 0; border-bottom: 2px solid #0D47A1; margin-bottom: 10px; }
        .cr-box { background: #FCE4EC; padding: 15px; border-radius: 10px; border-left: 5px solid #F06292; text-align: center; font-weight: bold; }
        .weight-box { background: #FFFDE7; padding: 15px; border-radius: 10px; border-left: 5px solid #FDD835; }
        .prod-card { background: white; border: 2px solid #E0E0E0; border-radius: 10px; padding: 20px; position: relative; margin-top: 15px; transition: 0.3s; }
        .rank-badge { position: absolute; top: -15px; left: -15px; background: #FBC02D; color: #0D47A1; width: 35px; height: 35px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: 16px; border: 2px solid white; }
        .status-badge { padding: 5px 10px; border-radius: 15px; font-size: 13px; font-weight: bold; }
        .status-Cho_xac_nhan { background-color: #FFF9C4; color: #F57F17; }
        .status-Đang { background-color: #E3F2FD; color: #1976D2; }
        .status-Đã { background-color: #E8F5E9; color: #388E3C; }
        .cat-btn button { background-color: white !important; color: #0D47A1 !important; border: 2px solid #0D47A1 !important; border-radius: 10px; }
        .cat-btn-active button { background-color: #0D47A1 !important; color: white !important; border: 2px solid #0D47A1 !important; border-radius: 10px; }
        div.row-widget.stRadio > div[role="radiogroup"] { display: flex; justify-content: center; gap: 15px; }
    </style>
    """, unsafe_allow_html=True)

def fetch(ep):
    try:
        r = requests.get(f"{BACKEND_URL}/{ep}", timeout=5)
        return r.json() if r.status_code == 200 else None
    except: return None

def post(ep, data):
    try: return requests.post(f"{BACKEND_URL}/{ep}", json=data, timeout=5)
    except: return None

def put(ep, data):
    try: return requests.put(f"{BACKEND_URL}/{ep}", json=data, timeout=5)
    except: return None

def format_fraction(val):
    if val >= 0.99: return f"{int(round(val))}"
    return f"1/{int(round(1/val))}"

def calc_ahp(mat):
    n = mat.shape[0]
    weights = np.mean(mat / np.sum(mat, axis=0), axis=1)
    ri = {1:0, 2:0, 3:0.58, 4:0.9, 5:1.12, 6:1.24, 7:1.32, 8:1.41, 9:1.45}
    l_max = np.sum(np.dot(mat, weights) / (n * weights))
    ci = (l_max - n) / (n - 1) if n > 1 else 0
    cr = ci / ri.get(n, 1.0)
    return weights, cr

def add_to_cart(product):
    for item in st.session_state.cart:
        if item['id'] == product['id']:
            item['so_luong'] += 1
            return
    img = product.get('hinh_anh', 'https://placehold.co/100x100/E3F2FD/0D47A1?text=IMG')
    st.session_state.cart.append({'id': product['id'], 'ten_san_pham': product['ten_san_pham'], 'gia': product['gia_niem_yet'], 'so_luong': 1, 'hinh_anh': img})