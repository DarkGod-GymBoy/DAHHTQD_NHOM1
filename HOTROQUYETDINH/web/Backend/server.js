const express = require('express');
const sql = require('mssql');
const cors = require('cors');

const app = express();
app.use(cors());
app.use(express.json()); // Để đọc được dữ liệu JSON gửi lên

// --- 1. CẤU HÌNH KẾT NỐI DATABASE ---
const config = {
    user: 'sa',
    password: '123456', 
    server: 'DESKTOP-14EN609\\QLPG', 
    database: 'NetworkDSS',
    options: { encrypt: false, trustServerCertificate: true }
};

// Khởi tạo Connection Pool (Tối ưu hiệu năng)
const poolPromise = new sql.ConnectionPool(config)
    .connect()
    .then(pool => {
        console.log(' Đã kết nối thành công tới SQL Server');
        return pool;
    })
    .catch(err => console.log(' Lỗi kết nối Database: ', err));



// PHẦN 1: AUTHENTICATION (ĐĂNG NHẬP / ĐĂNG KÝ)


app.post('/api/login', async (req, res) => {
    const { ten_dang_nhap, mat_khau } = req.body;
    try {
        const pool = await poolPromise;
        const result = await pool.request()
            .input('u', sql.VarChar, ten_dang_nhap).input('p', sql.VarChar, mat_khau)
            .query('SELECT id, ho_ten, vai_tro FROM NguoiDung WHERE ten_dang_nhap = @u AND mat_khau = @p');
        
        if (result.recordset.length > 0) res.json(result.recordset[0]);
        else res.status(401).json({ error: "Sai tài khoản hoặc mật khẩu!" });
    } catch (err) { res.status(500).json({ error: err.message }); }
});

app.post('/api/register', async (req, res) => {
    const { ho_ten, ten_dang_nhap, mat_khau, email, so_dien_thoai, dia_chi } = req.body;
    try {
        const pool = await poolPromise;
        await pool.request()
            .input('n', sql.NVarChar, ho_ten).input('u', sql.VarChar, ten_dang_nhap)
            .input('p', sql.VarChar, mat_khau).input('e', sql.VarChar, email)
            .input('ph', sql.VarChar, so_dien_thoai).input('a', sql.NVarChar, dia_chi)
            .query(`INSERT INTO NguoiDung (ho_ten, ten_dang_nhap, mat_khau, email, so_dien_thoai, dia_chi, vai_tro) 
                    VALUES (@n, @u, @p, @e, @ph, @a, 'khach_hang')`);
        res.json({ message: "Đăng ký thành công!" });
    } catch (err) { res.status(500).json({ error: "Tên đăng nhập đã tồn tại hoặc lỗi dữ liệu!" }); }
});



// PHẦN 2: PUBLIC APIs (DỮ LIỆU DÙNG CHUNG CHO CẢ KHÁCH VÀ ADMIN)


app.get('/api/criteria', async (req, res) => {
    try {
        const pool = await poolPromise;
        const result = await pool.request().query('SELECT tc.*, ntc.ten_nhom FROM TieuChi tc JOIN NhomTieuChi ntc ON tc.id_nhom = ntc.id');
        res.json(result.recordset);
    } catch (err) { res.status(500).json({ error: err.message }); }
});

app.get('/api/expert-weights', async (req, res) => {
    try {
        const pool = await poolPromise;
        const result = await pool.request().query('SELECT * FROM DiemTieuChiNhaCungCap');
        res.json(result.recordset);
    } catch (err) { res.status(500).json({ error: err.message }); }
});

app.get('/api/products', async (req, res) => {
    try {
        const pool = await poolPromise;
        // Bổ sung LEFT JOIN với bảng DanhMuc để lấy ten_danh_muc
        const result = await pool.request().query(`
            SELECT sp.*, ncc.ten_nha_cung_cap, dm.ten_danh_muc 
            FROM SanPham sp 
            JOIN NhaCungCap ncc ON sp.id_nha_cung_cap = ncc.id 
            LEFT JOIN DanhMuc dm ON sp.id_danh_muc = dm.id
            WHERE sp.trang_thai = 1
        `);
        res.json(result.recordset);
    } catch (err) { res.status(500).json({ error: err.message }); }
});
app.get('/api/categories', async (req, res) => {
    try {
        const pool = await poolPromise;
        const result = await pool.request().query('SELECT * FROM DanhMuc');
        res.json(result.recordset);
    } catch (err) { res.status(500).json({ error: err.message }); }
});

app.get('/api/payment-methods', async (req, res) => {
    try {
        const pool = await poolPromise;
        const result = await pool.request().query('SELECT * FROM PhuongThucThanhToan');
        res.json(result.recordset);
    } catch (err) { res.status(500).json({ error: err.message }); }
});



// PHẦN 3: CUSTOMER APIs (CHỨC NĂNG DÀNH RIÊNG CHO KHÁCH HÀNG)


// 3.1. Khách hàng lưu lịch sử tư vấn AHP
app.post('/api/save-evaluation', async (req, res) => {
    const { id_nguoi_dung, evaluations } = req.body;
    try {
        const pool = await poolPromise;
        const phienRes = await pool.request()
            .input('uid', sql.Int, id_nguoi_dung)
            .query('INSERT INTO PhienTuVan (id_nguoi_dung, ngay_tu_van) OUTPUT INSERTED.id VALUES (@uid, GETDATE())');
        
        const idPhien = phienRes.recordset[0].id;

        for (let item of evaluations) {
            await pool.request()
                .input('idPhien', sql.Int, idPhien)
                .input('idTC', sql.Int, item.id_tieu_chi)
                .input('diem', sql.Int, item.diem)
                .query('INSERT INTO ChiTietTuVan (id_phien_tu_van, id_tieu_chi, diem) VALUES (@idPhien, @idTC, @diem)');
        }
        res.json({ message: "Đã lưu lịch sử tư vấn!" });
    } catch (err) { res.status(500).json({ error: err.message }); }
});

// 3.2. Khách hàng đặt hàng (CÓ XỬ LÝ LƯU CHI TIẾT GIỎ HÀNG)
app.post('/api/orders', async (req, res) => {
    const { id_nguoi_dung, id_phuong_thuc, tong_tien, chi_tiet_gio_hang } = req.body;
    // chi_tiet_gio_hang là mảng: [{ id_san_pham: 1, so_luong: 2, gia: 50000 }, ...]

    const pool = await poolPromise;
    const transaction = new sql.Transaction(pool);
    
    try {
        await transaction.begin();
        const request = new sql.Request(transaction);

        // Tạo hóa đơn tổng
        const orderResult = await request
            .input('uid', sql.Int, id_nguoi_dung)
            .input('pmid', sql.Int, id_phuong_thuc)
            .input('total', sql.Decimal, tong_tien)
            .query(`INSERT INTO DonHang (id_nguoi_dung, id_phuong_thuc_thanh_toan, tong_tien, trang_thai_don_hang, ngay_dat_hang) 
                    OUTPUT INSERTED.id VALUES (@uid, @pmid, @total, 'Cho_xac_nhan', GETDATE())`);
        
        const idDonHangMoi = orderResult.recordset[0].id;

        // Lưu từng món hàng trong giỏ vào bảng ChiTietDonHang
        if (chi_tiet_gio_hang && chi_tiet_gio_hang.length > 0) {
            for (let item of chi_tiet_gio_hang) {
                const detailReq = new sql.Request(transaction);
                await detailReq
                    .input('oid', sql.Int, idDonHangMoi)
                    .input('pid', sql.Int, item.id_san_pham)
                    .input('qty', sql.Int, item.so_luong)
                    .input('price', sql.Decimal, item.gia)
                    .query(`INSERT INTO ChiTietDonHang (id_don_hang, id_san_pham, so_luong, gia) 
                            VALUES (@oid, @pid, @qty, @price)`);
            }
        }

        await transaction.commit(); // Thành công lưu tất cả
        res.json({ message: "Đặt hàng thành công!", id_don_hang: idDonHangMoi });
    } catch (err) { 
        await transaction.rollback(); // Lỗi thì hủy toàn bộ tác vụ
        res.status(500).json({ error: "Lỗi tạo đơn hàng: " + err.message }); 
    }
});

// 3.3. Khách hàng xem lịch sử mua hàng của chính mình
app.get('/api/orders/history/:userId', async (req, res) => {
    try {
        const pool = await poolPromise;
        const result = await pool.request()
            .input('uid', sql.Int, req.params.userId)
            .query(`
                SELECT dh.id, dh.tong_tien, dh.trang_thai_don_hang, dh.ngay_dat_hang, pt.ten_phuong_thuc 
                FROM DonHang dh
                LEFT JOIN PhuongThucThanhToan pt ON dh.id_phuong_thuc_thanh_toan = pt.id
                WHERE dh.id_nguoi_dung = @uid ORDER BY dh.ngay_dat_hang DESC
            `);
        res.json(result.recordset);
    } catch (err) { res.status(500).json({ error: err.message }); }
});

// 3.4. Khách hàng xem chi tiết 1 đơn hàng cụ thể
app.get('/api/orders/:orderId/details', async (req, res) => {
    try {
        const pool = await poolPromise;
        const result = await pool.request()
            .input('oid', sql.Int, req.params.orderId)
            .query(`
                SELECT ct.so_luong, ct.gia, sp.ten_san_pham 
                FROM ChiTietDonHang ct
                JOIN SanPham sp ON ct.id_san_pham = sp.id
                WHERE ct.id_don_hang = @oid
            `);
        res.json(result.recordset);
    } catch (err) { res.status(500).json({ error: err.message }); }
});



// PHẦN 4: ADMIN APIs (CHỨC NĂNG QUẢN TRỊ VIÊN)


// 4.1. Admin lấy dữ liệu thống kê Dashboard
app.get('/api/admin/stats', async (req, res) => {
    try {
        const pool = await poolPromise;
        const rev = await pool.request().query("SELECT ISNULL(FORMAT(ngay_dat_hang, 'MM-yyyy'), 'N/A') as Thang, SUM(ISNULL(tong_tien, 0)) as DoanhThu FROM DonHang GROUP BY FORMAT(ngay_dat_hang, 'MM-yyyy')");
        
        const inte = await pool.request().query(`
            SELECT tc.ten_tieu_chi, AVG(CAST(ct.diem AS FLOAT)) as DiemTrungBinh 
            FROM ChiTietTuVan ct JOIN TieuChi tc ON ct.id_tieu_chi = tc.id GROUP BY tc.ten_tieu_chi
        `);
        
        res.json({ revenue: rev.recordset || [], interest: inte.recordset || [] });
    } catch (err) { res.status(500).json({ error: err.message }); }
});

// 4.2. Admin xem TẤT CẢ đơn hàng trên hệ thống
app.get('/api/admin/orders', async (req, res) => {
    try {
        const pool = await poolPromise;
        const result = await pool.request().query(`
            SELECT dh.id, dh.tong_tien, dh.trang_thai_don_hang, dh.ngay_dat_hang, nd.ho_ten as ten_khach_hang 
            FROM DonHang dh
            JOIN NguoiDung nd ON dh.id_nguoi_dung = nd.id
            ORDER BY dh.ngay_dat_hang DESC
        `);
        res.json(result.recordset);
    } catch (err) { res.status(500).json({ error: err.message }); }
});

// 4.3. Admin duyệt đơn/Cập nhật trạng thái đơn hàng
app.put('/api/admin/orders/:orderId/status', async (req, res) => {
    const { trang_thai_don_hang } = req.body; // Ví dụ: 'Đang giao', 'Đã hoàn thành', 'Đã hủy'
    try {
        const pool = await poolPromise;
        await pool.request()
            .input('oid', sql.Int, req.params.orderId)
            .input('status', sql.NVarChar, trang_thai_don_hang)
            .query('UPDATE DonHang SET trang_thai_don_hang = @status WHERE id = @oid');
        res.json({ message: "Đã cập nhật trạng thái đơn hàng!" });
    } catch (err) { res.status(500).json({ error: err.message }); }
});

// Khởi động Server
app.listen(5000, () => console.log(' Backend Node.js chạy tại http://localhost:5000'));