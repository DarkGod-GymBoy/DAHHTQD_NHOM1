import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
from utils import fetch, post, format_fraction, calc_ahp, add_to_cart

# Hàm chuyển đổi số sang chuỗi AHP hiển thị Dropdown
def get_ahp_str(val):
    if val >= 1: return str(int(round(val)))
    return f"1/{int(round(1/val))}"

# Hàm vẽ Ma trận AHP động
def render_ahp_matrix(names, key_prefix, title, default_matrix=None, left_header="Tiêu chí"):
    st.markdown(f"#### 📍 {title}")
    n = len(names)
    cl, cr = st.columns([2.5, 1])
    
    ahp_keys = ["1/9", "1/8", "1/7", "1/6", "1/5", "1/4", "1/3", "1/2", "1", "2", "3", "4", "5", "6", "7", "8", "9"]
    ahp_vals = {k: eval(k) for k in ahp_keys}
    
    with cl:
        with st.container(border=True):
            st.markdown('<div style="background-color: #0D47A1; height: 5px; border-radius: 5px 5px 0 0; margin-bottom: 15px;"></div>', unsafe_allow_html=True)
            h_cols = st.columns([1.5] + [1]*n)
            h_cols[0].markdown(f"<div style='text-align:center; font-weight:bold; font-size:13px; color:#0D47A1; margin-bottom:10px;'>{left_header}</div>", unsafe_allow_html=True)
            for idx, name in enumerate(names):
                h_cols[idx+1].markdown(f"<div style='text-align:center; font-weight:bold; font-size:12px; color:#333; margin-bottom:10px;'>{name}</div>", unsafe_allow_html=True)
            
            mat = np.ones((n, n))
            for i in range(n):
                grid = st.columns([1.5] + [1]*n)
                grid[0].markdown(f"<div style='padding-top:10px; font-size:13px;'><b>{names[i]}</b></div>", unsafe_allow_html=True)
                for j in range(n):
                    if i < j:
                        def_val = 1.0
                        if default_matrix is not None: def_val = default_matrix[i][j]
                        def_str = get_ahp_str(def_val)
                        def_idx = ahp_keys.index(def_str) if def_str in ahp_keys else 8
                        
                        sel_str = grid[j+1].selectbox("", options=ahp_keys, index=def_idx, key=f"{key_prefix}_{i}_{j}", label_visibility="collapsed")
                        val = ahp_vals[sel_str]
                        mat[i,j] = val; mat[j,i] = 1/val
                    elif i == j: 
                        grid[j+1].markdown("<div style='text-align:center; padding-top:10px; font-weight:bold;'>1</div>", unsafe_allow_html=True)
                    else: 
                        grid[j+1].markdown(f"<div style='text-align:center; padding-top:10px; color:#555; font-weight:bold;'>{get_ahp_str(mat[i,j])}</div>", unsafe_allow_html=True)
            st.markdown('<div style="margin-bottom: 10px;"></div>', unsafe_allow_html=True)
    with cr:
        w, cr_val = calc_ahp(mat)
        st.markdown(f'<div class="weight-box"><b>Trọng số:</b><br>' + "<br>".join([f"{names[k]}: {w[k]:.4f}" for k in range(n)]) + '</div>', unsafe_allow_html=True)
        color = "green" if cr_val < 0.1 else "red"
        st.markdown(f'<div class="cr-box" style="margin-top:10px;">CR: <span style="color:{color};">{cr_val:.4f}</span></div>', unsafe_allow_html=True)
        if cr_val >= 0.1:
            st.markdown("<p style='color:red; font-size:13px; text-align:center; font-weight:bold; margin-top:5px;'>CR >= 0.1. Yêu cầu điều chỉnh lại!</p>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    return w, cr_val

@st.dialog("Chi tiết sản phẩm")
def view_product_details(p):
    img = p.get('hinh_anh', 'https://placehold.co/400x300/E3F2FD/0D47A1?text=Image')
    if not img: img = 'https://placehold.co/400x300/E3F2FD/0D47A1?text=Image'
    st.image(img, use_container_width=True)
    st.subheader(p['ten_san_pham'])
    st.write(f"Nhà cung cấp: **{p.get('ten_nha_cung_cap', 'Đang cập nhật')}**")
    st.write(f"Giá niêm yết: **{p['gia_niem_yet']:,} VNĐ**")
    st.markdown("---")
    st.write("Thông số kỹ thuật chi tiết đang được cập nhật từ nhà cung cấp.")
    st.markdown('<div class="order-btn">', unsafe_allow_html=True)
    if st.button("Thêm vào giỏ", key=f"d_add_{p['id']}"):
        add_to_cart(p); st.toast("Đã thêm vào giỏ hàng!"); st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

# ================= GIAO DIỆN CHÍNH =================
def render_customer():
    user = st.session_state.user_info
    cart_count = sum(item['so_luong'] for item in st.session_state.cart)
    
    c1, c2, c3 = st.columns([2.5, 7, 1.5])
    with c1: st.markdown(f"<h3 style='color:#0D47A1; margin-top:5px;'>Chào, {user['ho_ten']}</h3>", unsafe_allow_html=True)
    with c2: 
        st.markdown("<div style='margin-top: 10px;'></div>", unsafe_allow_html=True)
        menu = ["Trang chủ", "Tư vấn & Gợi ý", "Cửa hàng sản phẩm", f"Giỏ hàng ({cart_count})", "Lịch sử đơn hàng"]
        page = st.radio("Menu", menu, horizontal=True, label_visibility="collapsed")
    with c3:
        st.markdown('<div class="logout-btn" style="margin-top: 8px;">', unsafe_allow_html=True)
        if st.button("Đăng xuất", use_container_width=True): 
            st.session_state.logged_in = False; st.session_state.cart = []; st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    st.markdown("<hr style='margin-top: 0px; margin-bottom: 30px; border: 1px solid #E0E0E0;'>", unsafe_allow_html=True)

    if page and not page.startswith("Giỏ hàng"): st.session_state.checkout_mode = False

    if page == "Trang chủ":
        st.title("Chào mừng đến với NetworkDSS")
        st.markdown("---")
        st.write("NetworkDSS (Decision Support System) là hệ thống chuyên gia giúp các trường học, cơ sở giáo dục và doanh nghiệp lựa chọn cấu hình hạ tầng mạng và nhà cung cấp dịch vụ tối ưu nhất dựa trên thuật toán AHP.")
        col1, col2 = st.columns(2)
        with col1: st.info("Phân tích AHP\n\nNhập dữ liệu yêu cầu thực tế của trường, hệ thống sẽ tính toán tìm ra giải pháp hoàn hảo.")
        with col2: st.success("Cửa hàng tích hợp\n\nXem và đặt mua trực tiếp các thiết bị mạng từ các nhà cung cấp uy tín ngay trên hệ thống.")

    elif page == "Tư vấn & Gợi ý":
        st.markdown(f'<div style="display:flex; justify-content:center; margin-bottom:20px;">' + "".join([f'<div style="width:35px; height:35px; border-radius:50%; background:{"#0D47A1" if st.session_state.step==i else "white"}; color:{"white" if st.session_state.step==i else "#0D47A1"}; border:2px solid #0D47A1; display:flex; align-items:center; justify-content:center; margin:0 10px; font-weight:bold;">{i}</div>' for i in range(1,7)]) + '</div>', unsafe_allow_html=True)

        if st.session_state.step == 1:
            st.subheader("Bước 1: Khảo sát hiện trạng & Nhu cầu hạ tầng")
            st.markdown("**I. Thông tin cơ bản**")
            with st.container(border=True):
                c1, c2 = st.columns(2)
                c1.text_input("Đơn vị công tác", value=user['ho_ten'])
                c1.selectbox("Quy mô thiết bị mạng dự kiến", ["Nhỏ (1-10 thiết bị)", "Vừa (10-20 thiết bị)", "Lớn (Trên 20 thiết bị)"])
                c2.selectbox("Mục đích sử dụng chính", ["Dạy học & Phòng máy tính", "Quản lý hành chính & Văn phòng", "Khu nội trú / Ký túc xá", "Tổng hợp toàn trường"])
                c2.selectbox("Tình trạng hạ tầng cáp quang khu vực", ["Đã có sẵn cáp", "Chưa có, cần khảo sát kéo mới", "Không rõ"])
            
            st.markdown("**II. Yêu cầu chi tiết về Nhà mạng (ISP)**")
            with st.container(border=True):
                c3, c4 = st.columns(2)
                c3.selectbox("Nhà mạng đang sử dụng hiện tại (nếu có)", ["Chưa lắp đặt", "Viettel", "FPT Telecom", "VNPT", "Mobifone", "Khác"])
                c3.selectbox("Nhà mạng đang quan tâm / Ưu tiên triển khai", ["Chưa quyết định", "FPT Telecom", "Viettel", "Vinaphone", "Mobifone"])
                c4.selectbox("Yêu cầu Băng thông tối thiểu", ["150 Mbps - 300 Mbps", "300 Mbps - 500 Mbps", "800 Mbps - 1 Gbps", "Cần hệ thống tư vấn"])
                c4.radio("Yêu cầu đặc thù về đường truyền", ["Tiêu chuẩn", "Cần IP tĩnh (Truy cập Camera/Server từ xa)", "Cần ưu tiên băng thông Quốc tế"], horizontal=False)

            st.markdown('<div class="order-btn">', unsafe_allow_html=True)
            if st.button("TIẾP THEO QUY TRÌNH AHP"): st.session_state.step = 2; st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

        elif st.session_state.step == 2:
            st.subheader("Bước 2: Đánh giá Ma trận Tiêu chí Tổng quát")
            with st.expander("Hướng dẫn phương pháp AHP", expanded=True):
                st.markdown("""
                Sử dụng các số từ **1 đến 9** (từ **Không quan tâm/Ngang nhau** đến **Rất quan tâm/Tuyệt đối**) để so sánh mức độ quan trọng của **Cột trái** so với **Hàng trên**. Bắt buộc Chỉ số nhất quán **CR < 0.1** (10%).
                """)
            
            main_def = [[1, 1/4, 1], [4, 1, 4], [1, 1/4, 1]]
            w_main, cr_main = render_ahp_matrix(["Các chi phí (C1)", "Tiêu chí kỹ thuật (C2)", "Dịch vụ & Quản lý (C3)"], "main", "Ma trận Tổng quát (C1, C2, C3)", main_def, "Tiêu chí")
            
            c_back, c_next = st.columns([1, 4])
            with c_back:
                st.markdown('<div class="back-btn">', unsafe_allow_html=True)
                if st.button("QUAY LẠI"): st.session_state.step = 1; st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
            with c_next:
                if st.button("TIẾP THEO", disabled=(cr_main >= 0.1)): 
                    st.session_state.w_main = w_main
                    st.session_state.step = 3
                    st.rerun()

        elif st.session_state.step == 3:
            st.subheader("Bước 3: Đánh giá Ma trận Tiêu chí Phụ")
            
            c1_def = [[1, 2, 3], [1/2, 1, 2], [1/3, 1/2, 1]]
            c2_def = [[1, 1/2, 2], [2, 1, 3], [1/2, 1/3, 1]]
            c3_def = [[1, 2, 1], [1/2, 1, 1/2], [1, 2, 1]]
            
            t1, t2, t3 = st.tabs(["C1. Nhóm tiêu chí Chi phí", "C2. Nhóm tiêu chí Kỹ thuật", "C3. Nhóm tiêu chí Dịch vụ & Quản lý"])
            with t1: w_c1, cr_c1 = render_ahp_matrix(["Giá thiết bị (C11)", "Chi phí triển khai (C12)", "Phí bảo trì (C13)"], "c1", "Tiêu chí phụ thuộc Chi phí (C1)", c1_def, "Tiêu chí")
            with t2: w_c2, cr_c2 = render_ahp_matrix(["Chịu tải (C21)", "Độ ổn định (C22)", "Bảo mật (C23)"], "c2", "Tiêu chí phụ thuộc Kỹ thuật (C2)", c2_def, "Tiêu chí")
            with t3: w_c3, cr_c3 = render_ahp_matrix(["Thương hiệu (C31)", "Quản lý (C32)", "Khả năng mở rộng (C33)"], "c3", "Tiêu chí phụ thuộc Dịch vụ (C3)", c3_def, "Tiêu chí")
            
            c_back, c_next = st.columns([1, 4])
            with c_back:
                st.markdown('<div class="back-btn">', unsafe_allow_html=True)
                if st.button("QUAY LẠI"): st.session_state.step = 2; st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
            with c_next:
                is_invalid = cr_c1 >= 0.1 or cr_c2 >= 0.1 or cr_c3 >= 0.1
                if st.button("TIẾP THEO", disabled=is_invalid): 
                    st.session_state.w_c1 = w_c1; st.session_state.w_c2 = w_c2; st.session_state.w_c3 = w_c3
                    st.session_state.step = 4
                    st.rerun()

        elif st.session_state.step == 4:
            st.subheader("Bước 4: Đánh giá Ma trận Phương án theo Tiêu chí")
            
            alts = ["Mobifone", "Vinaphone", "FPT Telecom", "Viettel"]
            
            c11_def = [[1, 1/2, 1/3, 1/5], [2, 1, 1/2, 1/3], [3, 2, 1, 1/2], [5, 3, 2, 1]]
            c12_def = [[1, 1, 1/3, 1/4], [1, 1, 1/2, 1/3], [3, 2, 1, 1], [4, 3, 1, 1]]
            c13_def = [[1, 1, 1/2, 1/5], [1, 1, 1/2, 1/4], [2, 2, 1, 1/3], [5, 4, 3, 1]]
            c21_def = [[1, 1, 1/5, 1/5], [1, 1, 1/4, 1/4], [5, 4, 1, 1], [5, 4, 1, 1]]
            c22_def = [[1, 1, 1/5, 1/7], [1, 1, 1/4, 1/5], [5, 4, 1, 1/2], [7, 5, 2, 1]]
            c23_def = [[1, 1, 1/3, 1/5], [1, 1, 1/3, 1/5], [3, 3, 1, 1/2], [5, 5, 2, 1]]
            c31_def = [[1, 1/2, 1/4, 1/6], [2, 1, 1/3, 1/5], [4, 3, 1, 1/2], [6, 5, 2, 1]]
            c32_def = [[1, 1, 1/4, 1/4], [1, 1, 1/4, 1/4], [4, 4, 1, 1], [4, 4, 1, 1]]
            c33_def = [[1, 1, 1/3, 1/4], [1, 1, 1/2, 1/3], [3, 2, 1, 1/2], [4, 3, 2, 1]]

            t1, t2, t3 = st.tabs(["I. Thuộc nhóm Chi phí (C1)", "II. Thuộc nhóm Kỹ thuật (C2)", "III. Thuộc nhóm Dịch vụ (C3)"])
            with t1:
                w_c11, cr_c11 = render_ahp_matrix(alts, "c11", "Giá thiết bị (C11)", c11_def, "Phương án")
                w_c12, cr_c12 = render_ahp_matrix(alts, "c12", "Chi phí triển khai (C12)", c12_def, "Phương án")
                w_c13, cr_c13 = render_ahp_matrix(alts, "c13", "Phí bảo trì (C13)", c13_def, "Phương án")
            with t2:
                w_c21, cr_c21 = render_ahp_matrix(alts, "c21", "Chịu tải (C21)", c21_def, "Phương án")
                w_c22, cr_c22 = render_ahp_matrix(alts, "c22", "Độ ổn định (C22)", c22_def, "Phương án")
                w_c23, cr_c23 = render_ahp_matrix(alts, "c23", "Bảo mật (C23)", c23_def, "Phương án")
            with t3:
                w_c31, cr_c31 = render_ahp_matrix(alts, "c31", "Thương hiệu (C31)", c31_def, "Phương án")
                w_c32, cr_c32 = render_ahp_matrix(alts, "c32", "Quản lý (C32)", c32_def, "Phương án")
                w_c33, cr_c33 = render_ahp_matrix(alts, "c33", "Khả năng mở rộng (C33)", c33_def, "Phương án")

            c_back, c_next = st.columns([1, 4])
            with c_back:
                st.markdown('<div class="back-btn">', unsafe_allow_html=True)
                if st.button("QUAY LẠI"): st.session_state.step = 3; st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
            with c_next:
                is_invalid = any(cr >= 0.1 for cr in [cr_c11, cr_c12, cr_c13, cr_c21, cr_c22, cr_c23, cr_c31, cr_c32, cr_c33])
                if st.button("TÍNH TOÁN KẾT QUẢ", disabled=is_invalid): 
                    st.session_state.w_alts = [w_c11, w_c12, w_c13, w_c21, w_c22, w_c23, w_c31, w_c32, w_c33]
                    st.session_state.step = 5
                    st.rerun()

        elif st.session_state.step == 5:
            st.subheader("Bước 5: Tổng hợp dữ liệu & Kết quả phân tích")
            
            wm = st.session_state.w_main
            w_c1 = st.session_state.w_c1
            w_c2 = st.session_state.w_c2
            w_c3 = st.session_state.w_c3
            
            global_sub = [
                wm[0]*w_c1[0], wm[0]*w_c1[1], wm[0]*w_c1[2],
                wm[1]*w_c2[0], wm[1]*w_c2[1], wm[1]*w_c2[2],
                wm[2]*w_c3[0], wm[2]*w_c3[1], wm[2]*w_c3[2]
            ]
            alts = ["Mobifone", "Vinaphone", "FPT Telecom", "Viettel"]
            w_alts = st.session_state.w_alts
            
            final_scores = [0, 0, 0, 0]
            for i in range(4):
                score = sum(global_sub[k] * w_alts[k][i] for k in range(9))
                final_scores[i] = score * 100
            
            winner_idx = np.argmax(final_scores)
            st.session_state.winner_isp = alts[winner_idx]

            df_pie = pd.DataFrame({"Phương án": alts, "Tỷ lệ phù hợp (%)": final_scores})
            
            col_chart, col_text = st.columns([2, 1])
            with col_chart:
                fig = px.pie(df_pie, values='Tỷ lệ phù hợp (%)', names='Phương án', hole=0.4, color_discrete_sequence=px.colors.qualitative.Set1)
                fig.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig, use_container_width=True)
            with col_text:
                st.markdown("<br><br>", unsafe_allow_html=True)
                st.dataframe(df_pie.sort_values("Tỷ lệ phù hợp (%)", ascending=False), hide_index=True)
                st.success(f"Dựa trên thuật toán AHP, phương án **{st.session_state.winner_isp}** là giải pháp tối ưu nhất dành cho bạn!")
            
            c_back, c_next = st.columns([1, 4])
            with c_back:
                st.markdown('<div class="back-btn">', unsafe_allow_html=True)
                if st.button("QUAY LẠI"): st.session_state.step = 4; st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
            with c_next:
                if st.button("XEM GỢI Ý SẢN PHẨM TỪ PHƯƠNG ÁN NÀY"): st.session_state.step = 6; st.rerun()

        elif st.session_state.step == 6:
            st.subheader("Bước 6: Gợi ý thiết bị phù hợp")
            winner_name = st.session_state.get('winner_isp', 'FPT Telecom')
            st.success(f"Các sản phẩm và gói cước đề xuất từ phương án chiến thắng: **{winner_name}**")
            
            prods = fetch("products")
            if prods:
                # ================= THUẬT TOÁN TÌM KIẾM MỞ RỘNG (FUZZY SEARCH) =================
                rec_prods = []
                w_lower = winner_name.lower()
                
                for p in prods:
                    db_name = p.get('ten_nha_cung_cap', '').lower()
                    is_match = False
                    
                    # 1. Tìm theo Tên (Khớp mọi thể loại sai chính tả)
                    if "fpt" in w_lower and "fpt" in db_name: is_match = True
                    elif "viettel" in w_lower and any(k in db_name for k in ["viettel", "vietel", "vettel", "vt"]): is_match = True
                    elif "vina" in w_lower and any(k in db_name for k in ["vnpt", "vina"]): is_match = True
                    elif "mobi" in w_lower and "mobi" in db_name: is_match = True
                    
                    # 2. Back-up: Tìm theo ID (Nếu Database mất cột ten_nha_cung_cap)
                    if not db_name:
                        isp_id = p.get('id_nha_cung_cap', 0)
                        if "fpt" in w_lower and isp_id == 1: is_match = True
                        elif "viettel" in w_lower and isp_id == 2: is_match = True
                        elif "vina" in w_lower and isp_id == 3: is_match = True
                        elif "mobi" in w_lower and isp_id == 4: is_match = True

                    if is_match:
                        rec_prods.append(p)
                # ================= KẾT THÚC THUẬT TOÁN TÌM KIẾM =================
                
                rec_prods = sorted(rec_prods, key=lambda x: x.get('gia_niem_yet', 0))[:4] 
                
                if not rec_prods:
                    st.info(f"Hiện tại không có sẵn sản phẩm của {winner_name} trong cơ sở dữ liệu.")
                else:
                    p_cols = st.columns(len(rec_prods))
                    for idx, p in enumerate(rec_prods):
                        with p_cols[idx]:
                            img = p.get('hinh_anh', 'https://placehold.co/400x300/E3F2FD/0D47A1?text=Image')
                            if not img: img = 'https://placehold.co/400x300/E3F2FD/0D47A1?text=Image'
                            st.markdown(f'''
                            <div class="prod-card" style="padding:10px;">
                                <div class="rank-badge">{idx+1}</div>
                                <img src="{img}" style="width:100%; border-radius:5px;">
                                <h4 style="color:#0D47A1; margin-top:10px; font-size:16px;">{p['ten_san_pham']}</h4>
                                <p style="color:#D32F2F; font-size:16px; font-weight:bold; margin:0;">{p['gia_niem_yet']:,} VNĐ</p>
                            </div>
                            ''', unsafe_allow_html=True)
                            st.markdown('<div class="order-btn" style="margin-top:10px;">', unsafe_allow_html=True)
                            if st.button("Thêm vào giỏ", key=f"rec_{p['id']}", use_container_width=True):
                                add_to_cart(p); st.toast("Đã thêm!"); st.rerun()
                            st.markdown('</div>', unsafe_allow_html=True)
            
            st.divider()
            st.markdown('<div class="back-btn">', unsafe_allow_html=True)
            if st.button("LÀM LẠI TỪ ĐẦU"): st.session_state.step = 1; st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    # ================= CÁC TRANG CÒN LẠI =================
    elif page == "Cửa hàng sản phẩm":
        st.header("Danh mục thiết bị & Gói cước")
        categories = fetch("categories")
        if categories:
            st.write("**Lọc nhanh theo danh mục:**")
            cat_list = [{"id": 0, "ten_danh_muc": "Tất cả"}] + categories
            cols_cat = st.columns(min(len(cat_list), 5))
            for i, cat in enumerate(cat_list):
                with cols_cat[i % len(cols_cat)]:
                    btn_class = "cat-btn-active" if st.session_state.active_category == cat['ten_danh_muc'] else "cat-btn"
                    st.markdown(f'<div class="{btn_class}">', unsafe_allow_html=True)
                    if st.button(cat['ten_danh_muc'], key=f"cat_{cat['id']}", use_container_width=True):
                        st.session_state.active_category = cat['ten_danh_muc']
                        st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)
            st.markdown("---")

        all_p = fetch("products")
        if all_p:
            df_prods = pd.DataFrame(all_p)
            if st.session_state.active_category != "Tất cả":
                if 'ten_danh_muc' in df_prods.columns: df_prods = df_prods[df_prods['ten_danh_muc'] == st.session_state.active_category]
            
            with st.container(border=True):
                st.markdown("**Công cụ tìm kiếm & bộ lọc:**")
                search_term = st.multiselect("Tìm theo tên sản phẩm:", df_prods['ten_san_pham'].tolist() if not df_prods.empty else [])
                c_filter1, c_filter2 = st.columns(2)
                nha_mang_list = ["Tất cả"] + (df_prods['ten_nha_cung_cap'].unique().tolist() if not df_prods.empty else [])
                sel_nhamang = c_filter1.selectbox("Lọc theo nhà mạng", nha_mang_list)
                sel_gia = c_filter2.selectbox("Sắp xếp theo giá", ["Mặc định", "Từ thấp đến cao", "Từ cao xuống thấp"])

            if search_term: df_prods = df_prods[df_prods['ten_san_pham'].isin(search_term)]
            if sel_nhamang != "Tất cả": df_prods = df_prods[df_prods['ten_nha_cung_cap'] == sel_nhamang]
            if sel_gia == "Từ thấp đến cao": df_prods = df_prods.sort_values(by='gia_niem_yet', ascending=True)
            elif sel_gia == "Từ cao xuống thấp": df_prods = df_prods.sort_values(by='gia_niem_yet', ascending=False)
            
            st.markdown(f"*(Tìm thấy {len(df_prods)} kết quả)*")
            if df_prods.empty: st.info("Không có sản phẩm phù hợp.")
            else:
                cols = st.columns(4)
                for idx, p in enumerate(df_prods.to_dict('records')):
                    with cols[idx % 4]:
                        with st.container(border=True):
                            img = p.get('hinh_anh', 'https://placehold.co/400x300/E3F2FD/0D47A1?text=Image')
                            if not img: img = 'https://placehold.co/400x300/E3F2FD/0D47A1?text=Image'
                            st.image(img, use_container_width=True)
                            st.markdown(f"<div style='font-weight:bold; font-size:14px; min-height:40px;'>{p['ten_san_pham']}</div>", unsafe_allow_html=True)
                            st.write(f"Giá: {p['gia_niem_yet']:,} VNĐ")
                            b1, b2 = st.columns(2)
                            with b1:
                                st.markdown('<div class="back-btn">', unsafe_allow_html=True)
                                if st.button("Chi tiết", key=f"det_{p['id']}", use_container_width=True): view_product_details(p)
                                st.markdown('</div>', unsafe_allow_html=True)
                            with b2:
                                st.markdown('<div class="order-btn">', unsafe_allow_html=True)
                                if st.button("Thêm", key=f"shop_{p['id']}", use_container_width=True):
                                    add_to_cart(p); st.toast("Đã thêm!"); st.rerun()
                                st.markdown('</div>', unsafe_allow_html=True)

    elif page and page.startswith("Giỏ hàng"):
        if not st.session_state.checkout_mode:
            st.header("Giỏ hàng của bạn")
            if not st.session_state.cart: st.info("Giỏ hàng đang trống.")
            else:
                total_price = 0
                for idx, item in enumerate(st.session_state.cart):
                    with st.container(border=True):
                        c1, c2, c3, c4, c5 = st.columns([1, 4, 2, 2, 1])
                        c1.image(item.get('hinh_anh', 'https://placehold.co/100x100/E3F2FD/0D47A1?text=IMG'), width=60)
                        c2.markdown(f"<div style='padding-top:15px;'><b>{item['ten_san_pham']}</b></div>", unsafe_allow_html=True)
                        c3.markdown(f"<div style='padding-top:15px;'>{item['gia']:,} VNĐ</div>", unsafe_allow_html=True)
                        qty = c4.number_input("SL", min_value=1, value=item['so_luong'], key=f"qty_{idx}")
                        st.session_state.cart[idx]['so_luong'] = qty
                        st.markdown('<div class="danger-btn" style="margin-top:28px;">', unsafe_allow_html=True)
                        if c5.button("Xóa", key=f"del_{idx}"): st.session_state.cart.pop(idx); st.rerun()
                        st.markdown('</div>', unsafe_allow_html=True)
                        total_price += item['gia'] * qty
                
                st.markdown("---")
                st.subheader(f"Tổng tạm tính: {total_price:,.0f} VNĐ")
                st.markdown('<div class="order-btn">', unsafe_allow_html=True)
                if st.button("TIẾN HÀNH THANH TOÁN", use_container_width=True):
                    st.session_state.checkout_mode = True; st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
        else: 
            st.header("Thanh toán đơn hàng")
            total_price = 0
            with st.container(border=True):
                st.markdown("#### Thông tin sản phẩm")
                for item in st.session_state.cart:
                    st.write(f"- {item['so_luong']}x **{item['ten_san_pham']}** - {item['gia']*item['so_luong']:,} VNĐ")
                    total_price += item['gia'] * item['so_luong']
            st.subheader(f"Tổng phải thanh toán: {total_price:,.0f} VNĐ")
            pm_data = fetch("payment-methods")
            if pm_data:
                pm_dict = {p['ten_phuong_thuc']: p['id'] for p in pm_data}
                sel_pm = st.selectbox("Chọn phương thức thanh toán:", list(pm_dict.keys()))
                c_back, c_order = st.columns([1, 2])
                with c_back:
                    st.markdown('<div class="back-btn">', unsafe_allow_html=True)
                    if st.button("QUAY LẠI GIỎ HÀNG"): st.session_state.checkout_mode = False; st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)
                with c_order:
                    st.markdown('<div class="order-btn">', unsafe_allow_html=True)
                    if st.button("XÁC NHẬN ĐẶT HÀNG", use_container_width=True):
                        payload = {
                            "id_nguoi_dung": int(user['id']),
                            "id_phuong_thuc": int(pm_dict[sel_pm]),
                            "tong_tien": float(total_price),
                            "chi_tiet_gio_hang": [{"id_san_pham": int(i['id']), "so_luong": int(i['so_luong']), "gia": float(i['gia'])} for i in st.session_state.cart]
                        }
                        res = post("orders", payload)
                        if res and res.status_code == 200:
                            st.success("Tạo đơn hàng thành công!")
                            st.session_state.cart = []; st.session_state.checkout_mode = False
                        else: st.error(f"Lỗi: {res.text if res else 'Không có kết nối'}")
                    st.markdown('</div>', unsafe_allow_html=True)

    elif page == "Lịch sử đơn hàng":
        st.header("Lịch sử đặt hàng")
        history = fetch(f"orders/history/{user['id']}")
        if history:
            for order in history:
                status_class = order['trang_thai_don_hang'].split()[0] 
                with st.expander(f"Đơn hàng #{order['id']} - Ngày: {order['ngay_dat_hang'][:10]} - Tổng: {order['tong_tien']:,} VNĐ"):
                    st.markdown(f"Trạng thái: <span class='status-badge status-{status_class}'>{order['trang_thai_don_hang']}</span>", unsafe_allow_html=True)
                    st.write(f"Phương thức: {order['ten_phuong_thuc']}")
                    details = fetch(f"orders/{order['id']}/details")
                    if details: st.table(pd.DataFrame(details)[['ten_san_pham', 'so_luong', 'gia']])
        else: st.info("Bạn chưa có đơn hàng nào.")