import streamlit as st
import pandas as pd
import plotly.express as px
from utils import fetch, put

def render_admin():
    user = st.session_state.user_info
    
    # Thanh Navigation ngang
    c1, c2, c3 = st.columns([2.5, 7, 1.5])
    with c1: st.markdown(f"<h3 style='color:#0D47A1;'>Chào, Admin {user['ho_ten']}</h3>", unsafe_allow_html=True)
    with c2: page = st.radio("Menu", ["Bảng điều khiển", "Quản lý đơn hàng"], horizontal=True, label_visibility="collapsed")
    with c3:
        st.markdown('<div class="logout-btn">', unsafe_allow_html=True)
        if st.button("Đăng xuất"): st.session_state.logged_in = False; st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    st.markdown("<hr style='margin-top: 0px; margin-bottom: 30px;'>", unsafe_allow_html=True)

    if page == "Bảng điều khiển":
        st.header("Thống kê Quản trị")
        stats = fetch("admin/stats")
        if stats:
            rev = stats.get('revenue', [])
            st.metric("Tổng doanh thu", f"{sum(i['DoanhThu'] for i in rev):,.0f} VNĐ")
            int_df = pd.DataFrame(stats.get('interest', []))
            if not int_df.empty:
                st.plotly_chart(px.bar(int_df, y='ten_tieu_chi', x='DiemTrungBinh', orientation='h'), use_container_width=True)

    elif page == "Quản lý đơn hàng":
        st.header("Quản lý toàn bộ đơn hàng")
        orders = fetch("admin/orders")
        if orders:
            for order in orders:
                status_class = order['trang_thai_don_hang'].split()[0]
                with st.expander(f"Mã đơn: #{order['id']} | Khách: {order['ten_khach_hang']} | Ngày: {order['ngay_dat_hang'][:10]}"):
                    c_info, c_action = st.columns([2, 1])
                    c_info.markdown(f"Trạng thái: <span class='status-badge status-{status_class}'>{order['trang_thai_don_hang']}</span>", unsafe_allow_html=True)
                    c_info.write(f"Tổng tiền: **{order['tong_tien']:,} VNĐ**")
                    if c_info.checkbox("Xem chi tiết", key=f"chk_{order['id']}"):
                        details = fetch(f"orders/{order['id']}/details")
                        if details: c_info.table(pd.DataFrame(details)[['ten_san_pham', 'so_luong']])
                    
                    new_status = c_action.selectbox("Đổi trạng thái:", ["Cho_xac_nhan", "Dang_giao", "Hoan_thanh", "Da_huy"], key=f"sel_{order['id']}")
                    st.markdown('<div class="order-btn">', unsafe_allow_html=True)
                    if c_action.button("Cập nhật", key=f"upd_{order['id']}"):
                        put(f"admin/orders/{order['id']}/status", {"trang_thai_don_hang": new_status})
                        st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)