import requests
import time
import logging
from typing import List, Dict, Optional, Tuple, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

import app_config

# Thiết lập logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def call_data_api_dsb09_multithreaded_improved(
        relation_code: str,
        fields: List[str],
        sale_ids: List[str],
        page_size: int = 200,
        max_workers: int = 5,
        max_retries: int = 3,
        retry_backoff: float = 0.5,
        timeout: int = 30
) -> Optional[List[Dict]]:
    """
    Gọi API phân trang để lấy dữ liệu khách hàng sử dụng đa luồng với các cải tiến về xử lý lỗi và an toàn.

    :param relation_code: Mã quan hệ (ví dụ: 'CAREBY')
    :param fields: Danh sách các trường cần lấy
    :param sale_ids: Danh sách saleId
    :param page_size: Số lượng bản ghi mỗi trang
    :param max_workers: Số luồng tối đa chạy đồng thời
    :param max_retries: Số lần thử lại tối đa khi request thất bại
    :param retry_backoff: Thời gian chờ tăng dần giữa các lần retry (giây)
    :param timeout: Thời gian timeout cho mỗi request (giây)
    :return: Danh sách dữ liệu khách hàng hoặc None nếu có lỗi nghiêm trọng
    """
    url = "https://data-report-api-uat.vndirect.com.vn/private/ca/filter"
    headers = {
        'Content-Type': 'application/json',
        'api-key': app_config.settings.DATA_API_KEY,
        'Cookie': 'JSESSIONID=E4C9EC5F708D4C62D63458CD383BCC2B'
    }

    # Tạo session với retry
    session = requests.Session()
    retry_strategy = Retry(
        total=max_retries,
        backoff_factor=retry_backoff,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["POST"]
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)

    # Trước tiên, lấy tổng số trang có sẵn
    initial_payload = {
        "saleIds": sale_ids,
        "relationCode": relation_code,
        "q": "*:*",
        "fields": fields,
        "sortBy": "custid",
        "sort": "ASC",
        "pageIndex": 1,
        "pageSize": page_size
    }

    try:
        response = session.post(url, headers=headers, json=initial_payload, timeout=timeout)
        response.raise_for_status()
        data = response.json()
        total_pages = data.get("pagesAvailable", 0)
        first_page_items = data.get("pageItems", [])
        logger.info(f"Tổng số trang: {total_pages}")

        # Nếu chỉ có 1 trang, trả về kết quả luôn
        if total_pages <= 1:
            return first_page_items

    except requests.RequestException as e:
        logger.error(f"Lỗi nghiêm trọng khi lấy thông tin tổng số trang: {e}")
        return None

    # Hàm để lấy dữ liệu cho một trang
    def fetch_page(page_index) -> tuple[Any, Any] | tuple[Any, None]:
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
            response = session.post(url, headers=headers, json=payload, timeout=timeout)
            response.raise_for_status()
            data = response.json()
            page_items = data.get("pageItems", [])
            logger.info(f"Đã lấy trang {page_index} với {len(page_items)} bản ghi.")
            return page_index, page_items
        except requests.RequestException as e:
            logger.error(f"Lỗi sau khi đã retry khi gọi API tại trang {page_index}: {e}")
            # Đánh dấu lỗi để xử lý sau
            return page_index, None

    # Dictionary để lưu kết quả theo thứ tự trang
    results_dict = {1: first_page_items}  # Đã có trang đầu tiên
    failed_pages = []

    # Sử dụng ThreadPoolExecutor để chạy đa luồng, bắt đầu từ trang 2
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Tạo future cho mỗi trang từ trang 2 trở đi
        future_to_page = {executor.submit(fetch_page, page): page for page in range(2, total_pages + 1)}

        # Thu thập kết quả khi hoàn thành
        for future in as_completed(future_to_page):
            page_index, page_items = future.result()
            if page_items is not None:
                results_dict[page_index] = page_items
            else:
                failed_pages.append(page_index)

    # Xử lý các trang thất bại bằng cách thử lại tuần tự
    if failed_pages:
        logger.warning(f"Có {len(failed_pages)} trang thất bại, thử lại tuần tự: {failed_pages}")
        for page in failed_pages:
            for attempt in range(max_retries):
                try:
                    logger.info(f"Thử lại trang {page} lần {attempt + 1}")
                    time.sleep(retry_backoff * (2 ** attempt))  # Exponential backoff
                    _, retry_items = fetch_page(page)
                    if retry_items is not None:
                        results_dict[page] = retry_items
                        break
                except Exception as e:
                    logger.error(f"Lỗi khi thử lại trang {page} lần {attempt + 1}: {e}")

    # Kiểm tra xem có trang nào vẫn còn thiếu không
    missing_pages = [page for page in range(1, total_pages + 1) if
                     page not in results_dict or results_dict[page] is None]
    if missing_pages:
        logger.error(f"Vẫn còn {len(missing_pages)} trang bị thiếu sau khi thử lại: {missing_pages}")

    # Gộp kết quả theo thứ tự trang
    all_items = []
    for page in range(1, total_pages + 1):
        if page in results_dict and results_dict[page] is not None:
            all_items.extend(results_dict[page])

    logger.info(f"Tổng số bản ghi đã lấy: {len(all_items)}")

    # Nếu vẫn thiếu dữ liệu, cảnh báo
    if missing_pages:
        logger.warning(f"Đã hoàn thành nhưng thiếu dữ liệu từ {len(missing_pages)} trang")

    return all_items


import requests
import time
import logging
import threading
from typing import List, Dict, Optional, Tuple, Set
from concurrent.futures import ThreadPoolExecutor, as_completed
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import json
from datetime import datetime

# Thiết lập logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class APIClient:
    """
    Client để gọi API với các tính năng theo dõi và quản lý luồng
    """

    def __init__(self, base_url, headers, timeout=30, max_retries=3, retry_backoff=0.5):
        self.base_url = base_url
        self.headers = headers
        self.timeout = timeout

        # Tạo session với retry
        self.session = requests.Session()
        retry_strategy = Retry(
            total=max_retries,
            backoff_factor=retry_backoff,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["POST"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

        # Thống kê metrics
        self.metrics = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "retry_requests": 0,
            "total_time": 0,
            "start_time": None,
            "end_time": None
        }

        # Lock để bảo vệ metrics
        self._metrics_lock = threading.Lock()

    def post(self, endpoint, payload, track_metrics=True):
        """
        Thực hiện POST request với theo dõi metrics
        """
        if track_metrics and self.metrics["start_time"] is None:
            self.metrics["start_time"] = datetime.now()

        url = f"{self.base_url}{endpoint}"
        start_time = time.time()

        try:
            with self._metrics_lock:
                self.metrics["total_requests"] += 1

            response = self.session.post(
                url,
                headers=self.headers,
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()

            with self._metrics_lock:
                self.metrics["successful_requests"] += 1
                self.metrics["total_time"] += time.time() - start_time

            return response.json()

        except requests.RequestException as e:
            with self._metrics_lock:
                self.metrics["failed_requests"] += 1
                self.metrics["total_time"] += time.time() - start_time

            raise e

    def finalize_metrics(self):
        """
        Hoàn thiện metrics sau khi tất cả các request hoàn thành
        """
        with self._metrics_lock:
            self.metrics["end_time"] = datetime.now()
            if self.metrics["start_time"]:
                self.metrics["duration"] = (self.metrics["end_time"] - self.metrics["start_time"]).total_seconds()
            else:
                self.metrics["duration"] = None

        return self.metrics


def call_data_api_dsb09_optimized(
        relation_code: str,
        fields: List[str],
        sale_ids: List[str],
        page_size: int = 200,
        max_workers: int = 5,
        max_retries: int = 3,
        retry_backoff: float = 0.5,
        timeout: int = 30,
        batch_size: int = 50  # Số lượng trang tối đa xử lý cùng lúc
) -> Optional[Dict]:
    """
    Gọi API phân trang để lấy dữ liệu khách hàng sử dụng đa luồng với các cải tiến
    về xử lý lỗi, an toàn và theo dõi hiệu năng.

    :param relation_code: Mã quan hệ (ví dụ: 'CAREBY')
    :param fields: Danh sách các trường cần lấy
    :param sale_ids: Danh sách saleId
    :param page_size: Số lượng bản ghi mỗi trang
    :param max_workers: Số luồng tối đa chạy đồng thời
    :param max_retries: Số lần thử lại tối đa khi request thất bại
    :param retry_backoff: Thời gian chờ tăng dần giữa các lần retry (giây)
    :param timeout: Thời gian timeout cho mỗi request (giây)
    :param batch_size: Số lượng trang tối đa xử lý trong một lần
    :return: Dictionary chứa dữ liệu và metrics
    """
    base_url = "https://data-report-api-uat.vndirect.com.vn"
    endpoint = "/private/ca/filter"
    headers = {
        'Content-Type': 'application/json',
        'api-key': 'XfbzqSfvJu6o7JIvwYedSsuli4PX9yGvaieIu5VcXcI=',
        'Cookie': 'JSESSIONID=E4C9EC5F708D4C62D63458CD383BCC2B'
    }

    # Khởi tạo API client
    api_client = APIClient(
        base_url=base_url,
        headers=headers,
        timeout=timeout,
        max_retries=max_retries,
        retry_backoff=retry_backoff
    )

    # Khởi tạo theo dõi tiến độ
    progress = {
        "total_pages": 0,
        "completed_pages": 0,
        "failed_pages": set(),
        "retried_pages": set()
    }
    progress_lock = threading.Lock()

    # Trước tiên, lấy tổng số trang có sẵn
    initial_payload = {
        "saleIds": sale_ids,
        "relationCode": relation_code,
        "q": "*:*",
        "fields": fields,
        "sortBy": "custid",
        "sort": "ASC",
        "pageIndex": 1,
        "pageSize": page_size
    }

    try:
        data = api_client.post(endpoint, initial_payload)
        total_pages = data.get("pagesAvailable", 0)
        first_page_items = data.get("pageItems", [])

        with progress_lock:
            progress["total_pages"] = total_pages
            progress["completed_pages"] = 1  # Trang đầu tiên đã hoàn thành

        logger.info(f"Tổng số trang: {total_pages}")

        # Nếu chỉ có 1 trang, trả về kết quả luôn
        if total_pages <= 1:
            metrics = api_client.finalize_metrics()
            return {
                "data": first_page_items,
                "metrics": metrics,
                "progress": progress
            }

    except Exception as e:
        logger.error(f"Lỗi nghiêm trọng khi lấy thông tin tổng số trang: {e}")
        metrics = api_client.finalize_metrics()
        return {
            "data": None,
            "error": str(e),
            "metrics": metrics,
            "progress": progress
        }

    # Dictionary để lưu kết quả theo thứ tự trang
    results_dict = {1: first_page_items}  # Đã có trang đầu tiên

    # Hàm để lấy dữ liệu cho một trang
    def fetch_page(page_index) -> Tuple[int, List[Dict], Optional[str]]:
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
            data = api_client.post(endpoint, payload)
            page_items = data.get("pageItems", [])

            with progress_lock:
                progress["completed_pages"] += 1

            logger.info(f"Đã lấy trang {page_index} với {len(page_items)} bản ghi. "
                        f"Tiến độ: {progress['completed_pages']}/{progress['total_pages']} "
                        f"({(progress['completed_pages'] / progress['total_pages'] * 100):.1f}%)")

            return page_index, page_items, None

        except Exception as e:
            error_msg = f"Lỗi khi gọi API tại trang {page_index}: {str(e)}"
            logger.error(error_msg)

            with progress_lock:
                progress["failed_pages"].add(page_index)

            return page_index, None, error_msg

    # Xử lý các trang còn lại theo batch
    remaining_pages = list(range(2, total_pages + 1))

    for i in range(0, len(remaining_pages), batch_size):
        batch_pages = remaining_pages[i:i + batch_size]
        logger.info(f"Xử lý batch {i // batch_size + 1}/{(len(remaining_pages) + batch_size - 1) // batch_size}: "
                    f"Từ trang {batch_pages[0]} đến trang {batch_pages[-1]}")

        # Sử dụng ThreadPoolExecutor để chạy đa luồng cho batch hiện tại
        with ThreadPoolExecutor(max_workers=min(max_workers, len(batch_pages))) as executor:
            future_to_page = {executor.submit(fetch_page, page): page for page in batch_pages}

            # Thu thập kết quả khi hoàn thành
            for future in as_completed(future_to_page):
                page_index, page_items, error = future.result()
                if page_items is not None:
                    results_dict[page_index] = page_items
                # Lỗi đã được xử lý trong hàm fetch_page

    # Xử lý các trang thất bại bằng cách thử lại tuần tự
    failed_pages = list(progress["failed_pages"])
    if failed_pages:
        logger.warning(f"Có {len(failed_pages)} trang thất bại, thử lại tuần tự: {failed_pages}")

        for page in failed_pages:
            for attempt in range(max_retries):
                try:
                    logger.info(f"Thử lại trang {page} lần {attempt + 1}")
                    time.sleep(retry_backoff * (2 ** attempt))  # Exponential backoff

                    with progress_lock:
                        progress["retried_pages"].add(page)

                    page_index, retry_items, _ = fetch_page(page)
                    if retry_items is not None:
                        results_dict[page] = retry_items

                        with progress_lock:
                            if page in progress["failed_pages"]:
                                progress["failed_pages"].remove(page)

                        break
                except Exception as e:
                    logger.error(f"Lỗi khi thử lại trang {page} lần {attempt + 1}: {e}")

    # Kiểm tra xem có trang nào vẫn còn thiếu không
    missing_pages = [page for page in range(1, total_pages + 1) if
                     page not in results_dict or results_dict[page] is None]
    if missing_pages:
        logger.error(f"Vẫn còn {len(missing_pages)} trang bị thiếu sau khi thử lại: {missing_pages}")

    # Gộp kết quả theo thứ tự trang
    all_items = []
    for page in range(1, total_pages + 1):
        if page in results_dict and results_dict[page] is not None:
            all_items.extend(results_dict[page])

    # Hoàn thiện metrics
    metrics = api_client.finalize_metrics()

    # Cập nhật progress cuối cùng
    final_progress = {
        "total_pages": progress["total_pages"],
        "completed_pages": progress["completed_pages"],
        "failed_pages": list(progress["failed_pages"]),
        "retried_pages": list(progress["retried_pages"]),
        "success_rate": (progress["completed_pages"] - len(progress["failed_pages"])) / progress["total_pages"] * 100 if
        progress["total_pages"] > 0 else 0
    }

    logger.info(f"Tổng số bản ghi đã lấy: {len(all_items)}")
    logger.info(f"Tỉ lệ thành công: {final_progress['success_rate']:.1f}%")
    logger.info(f"Thời gian thực hiện: {metrics['duration']:.2f} giây")

    # Nếu vẫn thiếu dữ liệu, cảnh báo
    if missing_pages:
        logger.warning(f"Đã hoàn thành nhưng thiếu dữ liệu từ {len(missing_pages)} trang")

    return {
        "data": all_items,
        "metrics": metrics,
        "progress": final_progress,
        "missing_pages": missing_pages if missing_pages else None
    }
