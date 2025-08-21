import json

from pydantic import BaseModel

from openai import OpenAI
import app_config

client = OpenAI(api_key=app_config.settings.OPENAI_KEY)


class QuestionType(BaseModel):
    question_type: str
    answer: str


def classify_question(user_question: str) -> str:
    schema = {
        "name": "question_classification",
        "description": "Classify a user's question into one of three categories.",
        "parameters": {
            "type": "object",
            "properties": {
                "user_question": {
                    "type": "string",
                    "description": "The question posed by the user that needs to be classified."
                },
                "classification": {
                    "type": "string",
                    "description": "The classification of the user's question.",
                    "enum": ["greeting", "support", "analysis"]
                }
            },
            "required": ["user_question", "classification"],
            "additionalProperties": False
        }
    }

    system_prompt = (
        "Bạn là một hệ thống phân loại câu hỏi người dùng để điều phối luồng cho ứng dụng phân tích dữ liệu. "
        "Hãy sử dụng function gọi bên dưới để trả về cấu trúc JSON chứa câu hỏi và nhãn phân loại. "
        "Nếu chào hỏi thì chọn greeting"
        "Nếu hỏi về hỗ trợ thì chọn support"
        "Nếu hỏi về số liệu, thông tin khách hàng, hoặc bất cứ thông tin nào khác thì chọn analysis"
        "Chỉ được sử dụng đúng các nhãn: 'greeting', 'support', 'analysis'."
    )

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_question}
        ],
        functions=[schema],
        function_call={"name": "question_classification"},
        temperature=0
    )

    arguments = response.choices[0].message.function_call.arguments
    parsed = json.loads(arguments)
    return parsed["classification"]


def deep_analysis(prev_question, query_input):
    try:
        # Convert query result to a string if it's not already
        if not isinstance(query_input, str):
            query_input = str(query_input)

        # Call OpenAI API
        completion = client.chat.completions.create(
            model="gpt-3.5-turbo",  # Use the most advanced model available
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Bạn là một chuyên gia phân tích dữ liệu. "
                        "Nhiệm vụ của bạn là đọc dữ liệu dạng bảng và đưa ra các phân tích chuyên sâu (insight) có ý nghĩa. "
                        "Luôn trình bày bằng tiếng Việt, ngắn gọn, dễ hiểu, ưu tiên sử dụng bullet point."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        "Dữ liệu này là dữ liệu của khách hàng của công ty chứng khoán, là 1 phần của dữ liệu dạng customer360"
                        f"Đây là câu hỏi để trả ra dữ liệu đó: {prev_question}"
                        "Dưới đây là dữ liệu khách hàng:\n\n"
                        f"{query_input}\n\n"
                        "Hãy phân tích và trả lời:\n"
                        "1. Những insight đáng chú ý trong dữ liệu này là gì? Có thể chi tiết một chút\n"
                        "2. Có mối tương quan, xu hướng hoặc ngoại lệ nào nổi bật không? Nếu có tương quan xu hướng, hãy phân tích thêm\n"
                        "👉 Trình bày bằng tiếng Việt, ngắn gọn, rõ ràng, dùng bullet nếu hợp lý.\n"
                        # "👉 Nếu dữ liệu không đủ rõ, hãy nói rõ lý do."
                    )
                }
            ],
            max_tokens=1000,
            temperature=0.7
        )

        return completion.choices[0].message.content.strip()

    except Exception as e:
        return f"Lỗi trong quá trình phân tích: {str(e)}"

# def answer_function(question):
#     label = classify_question(question)
#     print(label)
#     if label == "greeting":
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system",
#                  "content": f"Bạn là bot hỗ trợ truy cứu thông tin khách hàng, nhớ trả lời bằng giọng bình thường "
#                             f"thân thiện"},
#                 {"role": "user", "content": question}
#             ],
#
#         )
#         return response.choices[0].message.content.strip()
#     if label == "support":
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system",
#                  "content": f"Hỗ trợ thông tin cho khách hàng. "
#                             f"Đây là các trường thông tin mà hệ thống sử dụng: {description_columns}"},
#                 {"role": "user", "content": question}
#             ],
#         )
#         return response.choices[0].message.content.strip()
#     if label == "analysis":
#         # response = st.session_state.agent.chat(question)
#         # print(response.last_code_executed)
#         # print(response.error)
#
#         return response
#
#
# def agent_process(question):
#     response = answer_function(
#         question
#         + ". Chuẩn hóa số liệu cho đẹp. "
#           "Nếu hỏi thông tin trường nào thì output lấy cả trường đó nữa. "
#           "Nếu bảo lấy toàn bộ thông tin thì hiển thị hết các trường"
#           "Còn không thì chỉ lấy thông tin cá nhân, không lấy thêm trường nào"
#           "Nếu trả ra dataframe, index bắt đầu từ 1"
#           "Không trả ra username"
#           "Với câu hỏi tên, luôn check gần đúng với trường fullname"
#
#         # "Ví dụ hỏi trạng thái đặt lệnh thì dataframe output có cả trường order_status"
#         + ". Nếu hỏi về thông tin cá nhân, chỉ lấy những trường sau:"
#           "Tên đăng nhập"
#           "Họ tên"
#           "Ngày sinh"
#           "Giới tính"
#           "Tỉnh/Thành phố"
#           "Quận/Huyện")
#
#     # st.session_state.analysis_response_type = type(response)
#
#     if isinstance(response, NumberResponse):
#         bot_answer = response
#         msg_type = "text"
#         st.success(bot_answer)
#     elif isinstance(response, str):
#         bot_answer = response
#         msg_type = "text"
#         st.success(bot_answer)
#     elif isinstance(response, StringResponse):
#         bot_answer = response
#         msg_type = "text"
#         st.success(bot_answer)
#     elif isinstance(response, DataFrameResponse):
#         df_data = response.to_dict()['value']
#         st.session_state.last_dataframe = df_data  # Lưu lại để dùng deep analysis
#         if df_data.empty:
#             bot_answer = "Không có"
#             st.success(bot_answer)
#             msg_type = "text"
#         else:
#             bot_answer = df_data
#             st.dataframe(bot_answer)
#             msg_type = "dataframe"
#         # if st.button("Phân tích"):
#         #     # Thực hiện phân tích sâu trên DataFrame
#         #     deep_analysis_result = f"Phân tích sâu cho DataFrame:"
#         #     # Lưu kết quả phân tích vào lịch sử hội thoại
#         #     st.session_state.messages.append(
#         #         {"role": "assistant", "msg_type": "text", "content": deep_analysis_result})
#         #     # Hiển thị kết quả phân tích như một tin nhắn từ chatbot
#         #     # with st.chat_message("assistant"):
#         #     st.success(deep_analysis_result)
#     elif isinstance(response, ChartResponse):
#         timestamp = int(time.time())
#         chart_path = f"chart_{timestamp}.png"
#         response.save(chart_path)
#         bot_answer = f"**Biểu đồ đã được tạo.** [Xem biểu đồ]({chart_path})"
#         st.image(chart_path)
#         msg_type = "text"
#     else:
#
#         bot_answer = "Xin lỗi, tôi không trả lời được câu này."
#         st.write(bot_answer)
#         msg_type = "text"
