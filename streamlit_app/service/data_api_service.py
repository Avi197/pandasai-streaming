import time
import traceback

import requests
from typing import List, Dict, Optional


def get_info_from_username(username: str):
    try:
        base_url = "https://accounts-uat.vndirect.com.vn/search/membership"

        # Encode the query to handle special characters
        query = f"domain:VND_STAFF_JD AND userName:{username}"
        url = f"{base_url}?query={requests.utils.quote(query)}"

        # Add appropriate authentication headers
        headers = {
            'Content-Type': 'application/json'
        }

        # Make the API call
        response = requests.get(url, headers=headers, timeout=10)

        # Check for successful response
        if response.status_code != 200:
            # st.error(f"API Error: {response.status_code} - {response.text}")
            return None

        # Parse response
        data = response.json()

        # Validate response structure
        if not data or 'data' not in data or 'pageItems' not in data['data'] or not data['data']['pageItems']:
            # st.error("Không tìm thấy thông tin người dùng")
            return None

        # Extract user details
        user_info = data['data']['pageItems'][0]
        user_id = user_info.get('userId')
        membership_type = user_info.get('membershipType')

        # Determine relation code based on membership type
        relation_code_mapping = {
            "BROKER": "CAREBY",
            "WEALTH_ADVISOR": "ASSET_CAREBY",
            "SSE_SERVICE_DESK": "CLIENT_CAREBY"
        }

        relation_code = relation_code_mapping.get(membership_type)

        if not user_id or not relation_code:
            # st.error("Thông tin người dùng không đầy đủ")
            return None

        return str(user_id), str(relation_code)

    except requests.RequestException as e:
        # st.error(f"Lỗi kết nối: {e}")
        # logging.error(f"API request failed: {e}")
        traceback.print_exc()
        return None

    except Exception as e:
        # st.error(f"Lỗi không xác định: {e}")
        # logging.error(f"Unexpected error: {e}")
        return None


def call_data_api_dsb09(
        relation_code: str,
        fields: List[str],
        sale_ids: List[str],
        page_size: int = 200
) -> Optional[List[Dict]]:
    """
    Gọi API phân trang để lấy dữ liệu khách hàng.

    :param relation_code: Mã quan hệ (ví dụ: 'CAREBY')
    :param fields: Danh sách các trường cần lấy
    :param sale_ids: Danh sách saleId
    :param page_size: Số lượng bản ghi mỗi trang
    :return: Danh sách dữ liệu khách hàng hoặc None nếu có lỗi
    """
    url = "https://data-report-api-uat.vndirect.com.vn/private/ca/filter"
    headers = {
        'Content-Type': 'application/json',
        'api-key': 'XfbzqSfvJu6o7JIvwYedSsuli4PX9yGvaieIu5VcXcI=',
        'Cookie': 'JSESSIONID=E4C9EC5F708D4C62D63458CD383BCC2B'
    }

    all_items = []
    page_index = 1

    while True:
        payload = {
            "saleIds": sale_ids,
            "relationCode": relation_code,
            "q": "*:*",
            "fields": fields,
            "sortBy": "custid",
            "sort": "ASC",
            "pageIndex": page_index,
            "pageSize": page_size
        }

        try:
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"Lỗi khi gọi API tại trang {page_index}: {e}")
            return None

        data = response.json()
        page_items = data.get("pageItems", [])
        all_items.extend(page_items)

        print(f"Đã lấy trang {page_index} với {len(page_items)} bản ghi.")

        if page_index >= data.get("pagesAvailable", 0):
            break

        page_index += 1
        time.sleep(0.1)  # Tránh gọi API quá nhanh

    print(f"Tổng số bản ghi đã lấy: {len(all_items)}")
    return all_items


def get_all_stock_data(acct_no, cust_id, page_size=200):
    base_url = "https://data-report-api-uat.vndirect.com.vn/private/ca/filter/stock-etf-cw"
    headers = {
        'api-key': 'XfbzqSfvJu6o7JIvwYedSsuli4PX9yGvaieIu5VcXcI=',
        'Cookie': 'JSESSIONID=D50B0818CBA201D242FC025D7065A427'
    }

    # If account_no is a list, convert it to a comma-separated string.

    all_items = []
    page = 1

    while True:
        params = {
            "account-no": acct_no,
            "cust-id": cust_id,
            "page": page,
            "size": page_size
        }

        response = requests.get(base_url, headers=headers, params=params)
        if response.status_code != 200:
            raise Exception(f"Failed to fetch data: {response.status_code} - {response.text}")

        data = response.json()
        items = data.get("pageItems", [])
        all_items.extend(items)

        # Check the total available pages in the response. If the current page is equal or exceeds, break out.
        if page >= data.get("pagesAvailable", 0):
            break

        page += 1

    return all_items
