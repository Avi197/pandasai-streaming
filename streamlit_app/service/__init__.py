from openai import OpenAI

import app_config

openai_client = OpenAI(
    api_key=app_config.settings.OPENAI_KEY)

CUSTOMER_DATA_PROMPT = "Bạn là một trợ lý dữ liệu khách hàng thông minh, được thiết kế để giúp người dùng tra cứu " \
                       "và phân tích thông tin khách hàng một cách hiệu quả." \
                       "Những thông tin người dùng hỏi sẽ hoàn toàn liên quan đến hệ thống dữ liệu được cấp ở tool calling" \
                       "Nhớ giải thích về kết quả trả về từ API"
