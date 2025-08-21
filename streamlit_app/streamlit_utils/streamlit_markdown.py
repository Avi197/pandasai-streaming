login_markdown = """
🔐 Vui lòng đăng nhập bằng tài khoản UAT:<br>
<strong>Username</strong>: <span style='font-size: 16px; font-weight: bold;'>ipa\\\\\\a.mg</span> hoặc <span style='font-size: 16px; font-weight: bold;'>ipa\\\\\\a.ae</span><br>
<strong>Password</strong>: <em>để trống</em><br>

⚠️ <strong>Lưu ý:</strong> Dữ liệu có thể không phản ánh hoàn toàn chính xác thực tế do đây là user fake, dùng cho tính năng phân quyền khách hàng riêng của từng user theo hệ thống của VND!
"""

grouped_fields_markdown = {
    "🧍 Thông tin cá nhân": [
        "Tên đăng nhập", "Họ tên", "Ngày sinh", "Giới tính", "Tỉnh/Thành phố", "Quận/Huyện"
    ],
    "💳 Tài khoản khách hàng": [
        "Số tài khoản", "Loại tài khoản", "Số tài khoản + loại tài khoản", "Mã khách hàng", "User ID",
        "Ngày mở tài khoản", "Trạng thái hợp đồng", "Trạng thái chữ ký", "Trạng thái đặt lệnh",
        "Nhà đầu tư chuyên nghiệp", "Trạng thái hoạt động", "Trạng thái IHC"
    ],
    # "🧑‍💼 Nhân viên chăm sóc": [
    #     "Account careby", "Asset careby", "Client refer", "Client careby",
    #     "Userid account careby", "Userid asset careby", "Userid client refer", "Userid client careby",
    #     "Phòng account careby", "Phòng asset careby", "Phòng client refer", "Phòng client careby"
    # ],
    "📊 Giao dịch & tài sản": [
        "Phí giao dịch cơ sở", "Phí giao dịch bậc thang", "Phí giao dịch", "NAV", "NAV Dlife", "NAV Dsip",
        "NAV Dstock",
        "NAV DStock TB 90 ngày", "NAV TB 90 ngày", "Giá trị khớp lệnh TB 90 ngày", "ROI", "ROI TB 90 ngày",
        "ROI TA Smart", "Dư nợ", "Dư nợ TB 90 ngày", "Tỷ lệ lãi vay", "RTT", "Tỷ lệ thay đổi NAV",
        "Tiền nộp",
        "Tiền rút", "Net nộp - rút", "Tổng tiền hiện có",
        "HTLS kỳ hạn", "HTLS qua đêm"

    ],

    "🛠️ Trạng thái sử dụng sản phẩm": [
        "Đang dùng sản phẩm", "Dùng sản phẩm trong 90 ngày", "Không dùng sản phẩm",
        "Đã đăng ký sản phẩm", "Chưa đăng ký sản phẩm"
    ]
}

instruction_markdown = """
<div style="font-size: 14px; line-height: 1.5;">

### 🧭 Hướng Dẫn Sử Dụng

- **🔎 Thanh bên trái:**  
  Hiển thị dữ liệu khách hàng dựa theo user đăng nhập. Bạn có thể ẩn/hiện khu vực này bằng cách nhấn nút **`<`**.

- **🤖 Tính năng hỗ trợ:**  
  Tôi có thể giúp bạn truy vấn, tổng hợp hoặc hiển thị dữ liệu khách hàng. Dưới đây là một số ví dụ mà bạn có thể thử:

<hr style="margin: 6px 0; border-top: 0.5px dashed rgba(0,0,0,0.2);" />

### 💡 Gợi Ý Câu Hỏi

- **📋 Thông Tin Chi Tiết:**
  - *"Lấy thông tin khách hàng này"*
  - *"Khách hàng này có NAV là bao nhiêu?"*

- **📊 Tổng Hợp Dữ Liệu:**
  - *"Top 10 khách hàng có NAV cao nhất"*
  - *"Top khách hàng chịu fee rate cao nhất"*

- **📈 Biểu Đồ Trực Quan:**
  - *"Vẽ biểu đồ tương quan giữa NAV và độ tuổi khách hàng"*

- **💬 Yêu Cầu Phụ:**  
  Ví dụ: *"Top 10 NAV, chuẩn hóa số cho đẹp"*

---

###### 🚧 **Lưu Ý:**

- Tôi vẫn đang trong quá trình học hỏi và hoàn thiện. Nếu có bất kỳ điều gì chưa chính xác, bạn vui lòng góp ý hoặc liên hệ với người tạo ra tôi: **son.phamhong2** (một cách nhẹ nhàng nhé 😅).
- Mọi phản hồi, đề xuất hay góp ý về tính năng đều rất quý giá và giúp tôi ngày càng trở nên thông minh hơn.

</div>

"""
