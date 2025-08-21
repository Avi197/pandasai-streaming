cust_description = {
    "username": "Tên đăng nhập của khách hàng",
    "fullname": "Họ tên khách hàng; tìm tương đối",
    "date_of_birth": "Ngày sinh của khách hàng",
    "province_name": "Tỉnh/thành phố nơi khách hàng sinh sống",
    "district_name": "Quận/huyện nơi khách hàng sinh sống",
    "sex": "Giới tính của khách hàng",
    "acctno": "Số tài khoản của khách hàng",
    "type": "Loại tài khoản",
    "acctno_type": "Kết hợp giữa số tài khoản và loại tài khoản",
    "custid": "Mã số khách hàng",
    "user_id": "Mã người dùng (user ID)",
    "contract_status": "Trạng thái hợp đồng: 'completed', 'contractive' (đang hoàn thiện), 'undefined'",
    "open_date_custid": "Ngày mở tài khoản",
    "signature_status": "Trạng thái xác thực chữ ký",
    "order_status": "Trạng thái đặt lệnh: 'active' hoặc 'pending'",
    "pro_investor_flag": "Nhà đầu tư chuyên nghiệp (flag)",
    "active_flag": "Trạng thái hoạt động tài khoản",
    "ihc_status": "Trạng thái hoàn thiện IHCW: 'R'(từ chối), 'S'(đã gửi), 'I'(chưa gửi), null(chưa thực hiện)",
    "fee_rate": "Tỷ lệ phí giao dịch cơ sở",
    "fee_rate_fix": "Tỷ lệ phí giao dịch cơ sở theo bậc thang",
    "trading_fee": "Phí giao dịch",
    "nav": "Tài sản ròng (NAV) của khách hàng. Nếu hỏi về tài sản tức là hỏi về NAV",
    "nav_dlife": "NAV danh mục DLife",
    "nav_dsip": "NAV danh mục DSIP",
    "nav_dstock": "NAV danh mục DStock",
    "avg_90days_dstock": "NAV trung bình 90 ngày của DStock",
    "avg_90days_nav": "NAV trung bình 90 ngày",
    "avg_90days_match_value": "Giá trị khớp lệnh trung bình 90 ngày",
    "roi": "Tỷ suất sinh lời hiện tại",
    "avg_90days_roi": "Tỷ suất sinh lời trung bình 90 ngày",
    "roi_ta_smart": "Tỷ suất sinh lời theo TA Smart",
    "debt_margin": "Dư nợ ký quỹ",
    "avg_90days_debt_amt": "Dư nợ trung bình 90 ngày",
    "debt_rate": "Lãi suất vay",
    "rtt": "RTT",
    "pct_nav_change": "Tỷ lệ thay đổi NAV so với ngày trước",
    "in_amt": "Tiền nộp",
    "out_amt": "Tiền rút",
    "net_amt": "Chênh lệch tiền nộp - rút",
    "total_cash_amt": "Tổng số tiền hiện có",

    # Tài sản khách hàng đang sở hữu (list dạng string)
    # "symbol_stock_etf_cw": "Danh sách mã cổ phiếu/ETF/CW; check bằng: WHERE 'VND' = ANY(symbol_stock_etf_cw)",
    "symbol_derivative": "Danh sách chứng khoán phái sinh",
    "symbol_oef": "Danh sách OEF",
    "symbol_vbond": "Danh sách VBond",
    "symbol_dbond": "Danh sách DBond",
    "symbol_other_bond": "Danh sách trái phiếu khác",

    # Dịch vụ sản phẩm
    "total_dmoney_amt": "HTLS kỳ hạn khách hàng đang sở hữu",
    "total_dcash_amt": "HTLS qua đêm khách hàng đang sở hữu",
    "active_last_day_product": "Sản phẩm sử dụng gần nhất",
    "active_90_days_product": (
        "Sản phẩm từng dùng trong 90 ngày; check: "
        "if 'tên_sản_phẩm' in active_90_days_product"
    ),
    "not_active_product": "Sản phẩm không sử dụng",
    "registered_product": "Sản phẩm đã đăng ký",
    "not_registered_product": (
        "Sản phẩm chưa đăng ký; check: "
        "if 'tên_sản_phẩm' in not_registered_product"
    ),
    "product_policy_list": "Danh sách chính sách sản phẩm áp dụng"
}

stock_description = {
    "acctNo": "Số tài khoản",
    "type": "Loại tài khoản",
    "custId": "Mã khách hàng",
    "userId": "Mã userid",
    "fullname": "Tên khách hàng",
    "symbol": (
        "Mã chứng khoán khách hàng đang sở hữu, "
        "là 3 chữ cái viết hoa, ví dụ: VND, HPG"
    ),
    "securityType": "Loại hình chứng khoán",
    "sector": (
        "Ngành của mã chứng khoán khách hàng đang sở hữu. "
        "Khi tính tỷ trọng theo ngành, cần tính: "
        "tổng giá trị các mã thuộc ngành đó / tổng giá trị toàn bộ danh mục."
    ),
    "totalQuantity": "Tổng số lượng chứng khoán",
    "tradeQuantity": "Số lượng chứng khoán khả dụng",
    "costPrice": "Giá vốn (tính theo chiều mua)",
    "marketPrice": "Giá thị trường",
    "costValue": "Giá trị vốn",
    "marketValue": "Giá trị thị trường",
    "pnl": "Giá trị lãi/lỗ Profit and Loss, tính bằng PnL = marketValue - costValue."
           "Dùng luôn trường này nếu hỏi về lãi lỗ",
    "pnlRatio": "Tỷ lệ lãi lỗ theo phần trăm của Profit and Loss ~ PnL ratio = (marketValue - costValue) / costValue * 100."
                "Dùng luôn trường này nếu hỏi về tỷ lệ lãi lỗ",
    # "pnl": "Lãi/lỗ đến ngày hiện tại, là dạng số tiền lãi/lỗ. "
    #        "Sử dụng luôn trường này, không cần tính lại lãi",
    # "pnlRatio": "Lãi/lỗ đến ngày hiện tại, là dạng tỷ lệ tiền lãi lỗ viết dưới dạng số. "
    #             "VD: pnlRatio=30 nghĩa là tỷ lệ pnl là 30%. "
    #             "Sử dụng luôn trường này, không cần tính lại tỉ lệ lãi",
    "depositQuantity": "Số lượng chứng khoán chờ lưu ký",
    "pendingQuantity": "Số lượng chứng khoán chờ giao dịch",
    "T1": "Chứng khoán mua chờ về T1",
    "T2": "Chứng khoán mua chờ về T2",
    "caReceiving": "Chứng khoán hưởng quyền chờ về",
    "mortageQuantity": "Chứng khoán cầm cố",
    "transferQuantity": "Chứng khoán chờ chuyển",
    "withdrawQuantity": "Chứng khoán chờ rút",
    "totalBlockedQuantity": "Chứng khoán phong tỏa"
}

instruction_prompt = """
Vui lòng trả lời câu hỏi trên theo các quy tắc sau:
1. Không hiển thị custid, user_id, acctno ở kết quả
2. Với các cột liên quan đến số, định dạng giá trị số theo chuẩn phân tách hàng nghìn
3. Nếu trả về DataFrame, bắt đầu index từ 1. Sắp xếp theo thứ tự giảm dần với trường thông tin mà người dùng hỏi
4. 'Tài sản' được hiểu là giá trị tài sản ròng (NAV) của khách hàng.
5. Nếu câu hỏi yêu cầu kết quả là số, chỉ trả về dạng số, không trả dạng DataFrame.
7. Nếu câu hỏi không liên quan đến dữ liệu, chỉ trả về một lời chào dạng chuỗi văn bản.
8. Khi yêu cầu thông tin cá nhân, chỉ cung cấp các trường: 'fullname', 'date_of_birth', 'sex', 'province_name', 'district_name'.
9. Khi yêu cầu toàn bộ thông tin, hãy lấy toàn bộ thông tin các trường , còn nếu hỏi thông tin nào thì output phải hiển thị thông tin đó
10. Hỏi về tên thì luôn tìm kiếm dạng like, không tìm kiếm dạng =
11. Luôn hiển thị cột tên đầu tiên
"""

stock_description_str = """
Below is the list of fields from the `stock_cust_owned` table and their descriptions:
acctNo: Account number
type: Account type
custId: Customer ID
userId: User ID
fullname: Customer’s full name
symbol: Stock symbol owned by the customer, 3 uppercase letters, e.g.: VND, HPG
securityType: Type of security
sector: Sector of the stock symbol. To calculate sector weight: total value of that sector ÷ total portfolio value
totalQuantity: Total quantity of shares
tradeQuantity: Available quantity of shares
costPrice: Cost price (purchase basis)
marketPrice: Market price
costValue: Cost value
marketValue: Market value
pnl: Profit and Loss value, PnL = marketValue - costValue. Use this field for profit/loss questions
pnlRatio: Profit and Loss ratio in %, (marketValue - costValue) / costValue * 100. Use this field for PnL ratio questions
depositQuantity: Quantity of shares pending deposit registration
pendingQuantity: Quantity of shares pending transaction
T1: Purchased shares pending settlement at T+1
T2: Purchased shares pending settlement at T+2
caReceiving: Entitled shares pending receipt
mortageQuantity: Pledged shares
transferQuantity: Shares pending transfer
withdrawQuantity: Shares pending withdrawal
totalBlockedQuantity: Blocked shares
"""

cust_description_str = """
Below is the list of fields from the `cust_info` mapping and their descriptions:
username: Customer’s login name
fullname: Customer’s full name; search approximately with SQL: WHERE fullname LIKE '%<name>%'
date_of_birth: Customer’s date of birth
province_name: Province/city where the customer resides
district_name: District where the customer resides
sex: Customer’s gender
acctno: Customer’s account number
type: Account type
acctno_type: Combination of account number and account type
custid: Customer ID
user_id: User ID
contract_status: Contract status: 'completed', 'contractive' (in progress), or 'undefined'
open_date_custid: Account opening date
signature_status: Signature authentication status
order_status: Order status: 'active' or 'pending'
pro_investor_flag: Professional investor flag
active_flag: Account active status
ihc_status: IHCW completion: 'R' (rejected), 'S' (submitted), 'I' (not submitted), or null (not started)
fee_rate: Base trading fee rate
fee_rate_fix: Tiered base trading fee rate
trading_fee: Trading fee
nav: Customer’s net asset value (NAV); use this field for asset queries
nav_dlife: NAV of DLife portfolio
nav_dsip: NAV of DSIP portfolio
nav_dstock: NAV of DStock portfolio
avg_90days_dstock: 90‑day average NAV of DStock
avg_90days_nav: 90‑day average NAV
avg_90days_match_value: 90‑day average matched order value
roi: Current return on investment
avg_90days_roi: 90‑day average ROI
roi_ta_smart: ROI per TA Smart
debt_margin: Margin loan balance
avg_90days_debt_amt: 90‑day average debt balance
debt_rate: Debt interest rate
rtt: RTT
pct_nav_change: NAV change percentage from the previous day
in_amt: Amount deposited
out_amt: Amount withdrawn
net_amt: Net deposit‑withdrawal amount
total_cash_amt: Total cash balance
symbol_stock_etf_cw: List of stock/ETF/CW symbols; query with: WHERE 'VND' = ANY(symbol_stock_etf_cw)
symbol_derivative: List of derivative securities
symbol_oef: List of OEFs
symbol_vbond: List of VBond
symbol_dbond: List of DBond
symbol_other_bond: List of other bonds
total_dmoney_amt: Term loan amount owned by the customer
total_dcash_amt: Overnight loan amount owned by the customer
active_last_day_product: Most recently used product
active_90_days_product: Products used within 90 days; check with: if 'product_name' in active_90_days_product
not_active_product: Products not used
registered_product: Registered products
not_registered_product: Unregistered products; check with: if 'product_name' in not_registered_product
product_policy_list: List of applicable product policies
"""
