import hashlib
import json
import traceback

import pandas as pd
import pandasai as pai
from pandas.api.types import is_list_like

from pandasai.data_loader.semantic_layer_schema import (
    Column,
    SemanticLayerSchema,
    Source,
)
from utils.llm_utils.prompt import cust_description, stock_description
from utils.llm_utils.fields_dsb09 import columns, description_columns, cust_data_int_columns, stock_data_int_columns, \
    stock_data_columns, cust_data_list_columns
from service.data_api_service import call_data_api_dsb09, get_all_stock_data
from concurrent.futures import ThreadPoolExecutor, as_completed


def extract_custids(records):
    return [record.get("custid") for record in records if "custid" in record]


def extract_acctnos(records):
    return [record.get("acctno") for record in records if "acctno" in record]


def split_chunks(list_acct, nums=200):
    if len(list_acct) > nums:
        chunks = [list_acct[i:i + 200] for i in range(0, len(list_acct), 200)]
    else:
        chunks = [list_acct]
    return chunks


def get_all_data_from_chunks(list_acct, cust_id="", chunk_size=200, max_workers=5):
    # Tách thành các chunks
    chunks = split_chunks(list_acct, chunk_size)
    # print(f"Đã chia danh sách {len(list_acct)} account numbers thành {len(chunks)} chunks")

    all_data = []
    processed_chunks = 0

    # Sử dụng ThreadPoolExecutor để gọi API song song
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Tạo các futures cho mỗi chunk
        futures = {executor.submit(fetch_data_for_chunk, chunk, cust_id): chunk for chunk in chunks}

        # Xử lý kết quả khi có
        for future in as_completed(futures):
            chunk = futures[future]
            try:
                data = future.result()
                # print(data)
                # current_len = len(all_data)
                all_data.extend(data)  # Nối dữ liệu vào all_data
                processed_chunks += 1

                print(f"Chunk {processed_chunks}/{len(chunks)}: Lấy được {len(data)} mục dữ liệu")
                print(f"Tổng số mục dữ liệu hiện tại: {len(all_data)} (thêm {len(data)} mục)")
            except Exception as e:
                print(f"Lỗi khi lấy dữ liệu cho chunk {len(chunk)} account numbers: {e}")

    print(f"Hoàn thành! Đã lấy tổng cộng {len(all_data)} mục dữ liệu từ {len(chunks)} chunks")

    # Chuyển đổi thành DataFrame
    # df = pd.DataFrame(all_data)

    return all_data


def fetch_data_for_chunk(chunk, cust_id=""):
    # Chuyển chunk (list các account numbers) thành chuỗi ngăn cách bởi dấu phẩy
    acct_no = ",".join(chunk)
    a = get_all_stock_data(acct_no, cust_id)
    # print(len(a))
    # if a:
    #     print(f"\n{acct_no}\n")
    return a


def extract_and_explode_lists(df, id_column='user_id'):
    exploded_tables = {}
    list_columns = [col for col in df.columns if df[col].apply(lambda x: isinstance(x, list)).any()]

    for col in list_columns:
        exploded_df = df[[id_column, col]].explode(col)
        exploded_tables[col] = exploded_df

    return exploded_tables


def preprocess_df_(df):
    """
    Tiền xử lý DataFrame từ JSON và tách các trường dạng list thành các DataFrame riêng biệt

    Args:
        df: DataFrame gốc từ JSON

    Returns:
        dict: Dictionary chứa DataFrame chính và các DataFrame phụ
    """
    # Tạo bản sao của DataFrame
    cp_d = df.copy()

    # Xác định các cột số và chuyển đổi
    int_columns = [
        'total_dmoney_amt', 'avg_90days_dstock', 'total_cash_amt', 'nav',
        'avg_90days_debt_amt', 'nav_dstock', 'nav_dsip', 'total_dcash_amt',
        'trading_fee', 'debt_margin', 'nav_dlife', 'net_amt', 'rtt',
        'avg_90days_nav', 'in_amt', 'out_amt'
    ]

    # Chuyển đổi các cột số
    cp_d[int_columns] = cp_d[int_columns].replace(',', '', regex=True).apply(pd.to_numeric, errors='coerce')

    # Chuyển đổi các cột ngày tháng
    cp_d['date_of_birth'] = pd.to_datetime(cp_d['date_of_birth'], format="%d/%m/%Y", errors='coerce')
    cp_d["open_date_custid"] = pd.to_datetime(cp_d["open_date_custid"], format="%d/%m/%Y", errors='coerce')
    cp_d = cp_d[list(columns.keys())]
    # print(list(columns.keys()))
    df.drop('symbol_stock_etf_cw', axis=1, inplace=True)

    # Tạo dictionary để lưu DataFrame chính và các DataFrame phụ
    result_dfs = {'main': cp_d}

    # Tìm các cột dạng list
    list_fields = [col for col in cp_d.columns if cp_d[col].apply(lambda x: isinstance(x, list)).any()]

    # Tạo các DataFrame phụ cho từng trường dạng list
    for field in list_fields:
        rows = []
        for index, row in cp_d.iterrows():
            user_id = row.get('user_id')
            field_value = row.get(field)

            if isinstance(field_value, list) and field_value:
                for value in field_value:
                    # Giữ nguyên tên cột thay vì đổi thành 'value'
                    rows.append({
                        'user_id': user_id,
                        field: value  # Sử dụng tên trường gốc thay vì 'value'
                    })

        if rows:  # Chỉ tạo DataFrame nếu có dữ liệu
            result_dfs[field] = pd.DataFrame(rows)

    return result_dfs


def preprocess_cust_data(df):
    cp_d = df.copy()

    # Xác định các cột số và chuyển đổi
    # int_columns = [
    #     'total_dmoney_amt', 'asssssvg_90days_dstock', 'total_cash_amt', 'nav',
    #     'avg_90days_debt_amt', 'nav_dstock', 'nav_dsip', 'total_dcash_amt',
    #     'trading_fee', 'debt_margin', 'nav_dlife', 'net_amt', 'rtt',
    #     'avg_90days_nav', 'in_amt', 'out_amt'
    # ]

    # Chuyển đổi các cột số
    cp_d[cust_data_int_columns] = cp_d[cust_data_int_columns].replace(',', '', regex=True).apply(pd.to_numeric,
                                                                                                 errors='coerce')

    # Chuyển đổi các cột ngày tháng
    cp_d['date_of_birth'] = pd.to_datetime(cp_d['date_of_birth'], format="%d/%m/%Y", errors='coerce')
    cp_d["open_date_custid"] = pd.to_datetime(cp_d["open_date_custid"], format="%d/%m/%Y", errors='coerce')
    cp_d = cp_d[list(columns.keys())]
    return cp_d


def preprocess_stock(df):
    # Make a copy and convert specified columns to numeric
    cp_d = df.copy()
    cp_d[stock_data_int_columns] = (
        cp_d[stock_data_int_columns]
        .replace(',', '', regex=True)
        .apply(pd.to_numeric, errors='coerce')
    )

    # Select only the desired columns
    cp_d = cp_d[list(stock_data_columns.keys())]

    # Remove rows where all of the specified columns are zero
    cols_to_check = ["totalQuantity", "costPrice", "tradeQuantity"]
    mask_all_zero = (cp_d[cols_to_check].to_numpy() == 0).all(axis=1)
    cp_d = cp_d.loc[~mask_all_zero]

    # Remove duplicate rows across all columns
    cp_d = cp_d.drop_duplicates()

    return cp_d


def data_api_to_pai_df(user_id, relation_code):
    cust_data = call_data_api_dsb09(sale_ids=[str(user_id)], fields=list(columns.keys()),
                                    relation_code=relation_code)
    list_acctno = extract_acctnos(cust_data)
    list_acctno_no_dup = list(dict.fromkeys(list_acctno))

    df_cust_data = pd.DataFrame(cust_data)
    df_cust_data = preprocess_cust_data(df_cust_data)
    df_stock = get_all_data_from_chunks(list_acctno_no_dup)
    df_stock = preprocess_stock(df_stock)
    df_cust_data_pai = pai.DataFrame(
        df_cust_data,
        _table_name="table_customer_info",
        _schema=SemanticLayerSchema(name="stock_customer_dataset_cared_by_user",
                                    # columns=[Column(**column) for column in
                                    #          description_columns],
                                    view=False,
                                    source=Source(
                                        type="parquet",
                                        path="data.parquet"),
                                    description=f"""
                                    Dưới đây là mô tả các cột của bảng dữ liệu thông tin của khách hàng:
                                    {json.dumps(cust_description, indent=2, ensure_ascii=False)}
                                    """
                                    ),
        description=f"""
        Dưới đây là mô tả các cột của bảng dữ liệu thông tin của khách hàng:
        {json.dumps(cust_description, indent=2, ensure_ascii=False)}
        """
    )
    df_stock_pai = pai.DataFrame(
        df_stock,
        _table_name="table_customer_stock_own",
        _schema=SemanticLayerSchema(name="stock_owned_by_customer",
                                    # columns=[Column(**column) for column in
                                    #          description_columns],
                                    view=False,
                                    source=Source(
                                        type="parquet",
                                        path="data.parquet"),
                                    description=f"""
                                    Gọi tới bảng này khi câu hỏi liên quan tới mã chứng khoán/ cổ phiếu như mã, cổ phiếu
                                    Dưới đây là mô tả các cột của bảng dữ liệu mã chứng khoán mà khách hàng sở hữu:
                                    {json.dumps(stock_description, indent=2, ensure_ascii=False)}
                                    """
                                    ),
        description=f"""
        Dưới đây là mô tả các cột của bảng dữ liệu mã chứng khoán mà khách hàng sở hữu:
        {json.dumps(stock_description, indent=2, ensure_ascii=False)}
        """
    )
    return df_cust_data_pai, df_stock_pai


def add_data_hash(df: pd.DataFrame, pkeys: list[str]) -> pd.DataFrame:
    """
    Adds a 'data_hash' column to the DataFrame, hashing all non-primary-key fields.
    Handles scalar values, datetime-like values, and list-like (array) values robustly.
    """

    def mk_hash(row):
        parts = []
        for col, val in row.items():
            if col in pkeys:
                continue

            # Handle missing scalar values
            if not is_list_like(val) and pd.isna(val):
                parts.append("")

            # Handle datetime-like objects
            elif hasattr(val, "isoformat"):
                parts.append(val.isoformat())

            # Handle list-like or array-like values
            elif is_list_like(val):
                # Convert each element to string (or isoformat if available), join with commas
                elem_strs = []
                for x in val:
                    if pd.isna(x):
                        elem_strs.append("")
                    elif hasattr(x, "isoformat"):
                        elem_strs.append(x.isoformat())
                    else:
                        elem_strs.append(str(x))
                parts.append(f"[{','.join(elem_strs)}]")

            # Handle all other types
            else:
                parts.append(str(val))

        # Join parts and compute MD5
        joined = "||".join(parts)
        return hashlib.md5(joined.encode("utf-8")).hexdigest()

    df = df.copy()
    df["data_hash"] = df.apply(mk_hash, axis=1)
    return df


def preprocess_cust_data_to_df(sale_id, json_data):
    """
    Normalize JSON, clean numeric & date columns, add sale_id, compute data_hash,
    and return columns in the desired order.
    """
    df = pd.json_normalize(json_data)

    date_cols = ['date_of_birth', 'open_date_custid']
    cols_order = list(columns.keys())  # your target column order
    int_cols = cust_data_int_columns  # list of thousand-sep columns

    cp = df.copy()

    for col in int_cols:
        cp[col] = (
            cp[col]
            .replace(",", "", regex=True)  # C-vectorized strip
            .pipe(pd.to_numeric, errors="coerce", downcast="integer")
            # .astype("Int64")  # pandas nullable int
        )

    for col in date_cols:
        cp[col] = pd.to_datetime(cp[col], format="%d/%m/%Y", errors="coerce")

    cp['sale_id'] = sale_id

    pkeys = ["sale_id", "acctno", "custid", "user_id", "acctno_type"]
    cp = cp.drop(columns=cust_data_list_columns)
    # no idea why the hell careby_flag is a thing, doc doesn't even mention it
    cp = cp.drop(columns="careby_flag")
    cp = add_data_hash(cp, pkeys)
    cp = cp.drop_duplicates(ignore_index=True)
    # 6) Reorder and return
    # cp[cols_order + ["data_hash"]]
    # return cp[['sale_id'] + cols_order + ["data_hash"]]
    return cp


def preprocess_stock_data_to_df(json_data):
    """
    Normalize JSON, clean numeric columns, filter out all-zero rows, remove duplicates,
    compute data_hash, and return the final DataFrame.
    """
    df = pd.json_normalize(json_data)

    cp = df.copy()
    int_cols = stock_data_int_columns  # columns with thousand separators
    cols_to_check = ["totalQuantity", "costPrice", "tradeQuantity"]

    for col in int_cols:
        cp[col] = (
            cp[col]
            .replace(",", "", regex=True)  # remove thousands sep
            .pipe(pd.to_numeric, errors="coerce")  # parse → float64
        )

    mask_all_zero = cp[cols_to_check].eq(0).all(axis=1)
    cp = cp.loc[~mask_all_zero].reset_index(drop=True)

    cp = cp.drop_duplicates(ignore_index=True)
    # rename to match col name in db
    cp.rename(
        columns={
            'acctNo': 'acctno',
            'custId': 'custid',
            'userId': 'user_id',
            'securityType': 'security_type',
            'totalQuantity': 'total_quantity',
            'tradeQuantity': 'trade_quantity',
            'costPrice': 'cost_price',
            'marketPrice': 'market_price',
            'costValue': 'cost_value',
            'marketValue': 'market_value',
            'pnlRatio': 'pnl_ratio',
            'depositQuantity': 'deposit_quantity',
            'pendingQuantity': 'pending_quantity',
            'T1': 't1',
            'T2': 't2',
            'caReceiving': 'ca_receiving',
            'mortageQuantity': 'mortage_quantity',
            'transferQuantity': 'transfer_quantity',
            'withdrawQuantity': 'withdraw_quantity',
            'totalBlockedQuantity': 'total_blocked_quantity',
        },
        inplace=True
    )
    pkeys = ["acctno", "custid", "user_id", "symbol"]

    cp = add_data_hash(cp, pkeys)

    return cp
