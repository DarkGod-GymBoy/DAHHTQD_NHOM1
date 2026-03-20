import streamlit as st
from utils import apply_custom_style, post

# Thiết lập trang & CSS (Ẩn Sidebar)
st.set_page_config(page_title="NetworkDSS", layout="wide", initial_sidebar_state="collapsed")
apply_custom_style()

# Quản lý State
if 'logged_in' not in st.session_state: st.session_state.logged_in = False
if 'user_info' not in st.session_state: st.session_state.user_info = None
if 'step' not in st.session_state: st.session_state.step = 1
if 'cart' not in st.session_state: st.session_state.cart = []
if 'checkout_mode' not in st.session_state: st.session_state.checkout_mode = False
if 'active_category' not in st.session_state: st.session_state.active_category = "Tất cả"

# MÀN HÌNH ĐĂNG NHẬP
if not st.session_state.logged_in:
    st.title("NetworkDSS - Hệ thống hỗ trợ ra quyết định")
    t1, t2 = st.tabs(["Đăng nhập", "Đăng ký"])
    
    with t1:
        with st.form("login_f"):
            u = st.text_input("Tên đăng nhập")
            p = st.text_input("Mật khẩu", type="password")
            if st.form_submit_button("ĐĂNG NHẬP"):
                res = post("login", {"ten_dang_nhap": u, "mat_khau": p})
                if res and res.status_code == 200:
                    st.session_state.logged_in = True
                    st.session_state.user_info = res.json()
                    st.session_state.cart = []
                    st.rerun()
                else: st.error("Sai tài khoản hoặc mật khẩu!")
    
    with t2:
        with st.form("reg_f"):
            c1, c2 = st.columns(2)
            fn = c1.text_input("Họ và tên"); un = c1.text_input("Tên tài khoản"); pw = c1.text_input("Mật khẩu", type="password")
            em = c2.text_input("Email"); ph = c2.text_input("Số điện thoại"); ad = st.text_area("Địa chỉ")
            if st.form_submit_button("ĐĂNG KÝ TÀI KHOẢN"):
                if post("register", {"ho_ten":fn, "ten_dang_nhap":un, "mat_khau":pw, "email":em, "so_dien_thoai":ph, "dia_chi":ad}):
                    st.success("Đăng ký thành công!")

# ĐIỀU HƯỚNG SAU KHI ĐĂNG NHẬP (ROUTER)
else:
    user = st.session_state.user_info
    
    if user['vai_tro'] == 'admin':
        from admin import render_admin
        render_admin()
    else:
        from customer import render_customer
        render_customer()