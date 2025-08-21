import json
import uuid
import time  # Đảm bảo có import time
import streamlit as st

import pandasai as pai
from streamlit_option_menu import option_menu

from pandasai.core.response.parser import ChartResponse, NumberResponse, StringResponse, DataFrameResponse

import app_config
from service.experiment.process_service import deep_analysis
from service.data_api_service import get_info_from_username
from streamlit_utils.streamlit_markdown import login_markdown, instruction_markdown, grouped_fields_markdown
from streamlit_utils.streamlit_style import menu_styles

from pandasai_litellm import LiteLLM

llm = LiteLLM(model="o4-mini",
              api_key=app_config.settings.OPENAI_KEY)

pai.config.set({
    "llm": llm,
    "save_logs": True,
    "verbose": False,
    "enable_cache": False,
    "max_retries": 2,
    "temperature": 0,
    "seed": 26
})


# def load_data(relation_code, user_id="2131309441758762"):
#     with st.spinner(f"Đang tải dữ liệu cho người dùng {user_id}..."):
#         try:
#
#             df_pai, symbol_stock_etf_cw_df_pai = data_api_to_pai_df(user_id=user_id, relation_code=relation_code)
#             st.session_state.symbol_stock_etf_cw_df_pai = symbol_stock_etf_cw_df_pai
#             st.session_state.df_pai = df_pai
#             st.session_state.agent = Agent([st.session_state.df_pai, st.session_state.symbol_stock_etf_cw_df_pai])
#
#             return True
#         except Exception as e:
#             st.error(f"Không thể tải dữ liệu: {str(e)}")
#             return False
# TODO: nhớ lắp script tự load dữ liệu daily vào postgres
# TODO: script nhớ có tiền xử lý định dạng các kiểu

def load_data():
    with st.spinner():
        try:
            st.session_state.cust_info = pai.load("data-ai/sale-cust-info")
            st.session_state.stock_cust_owned = pai.load("data-ai/stock-data")
        except Exception as e:
            st.error(f"Không thể tải dữ liệu: {str(e)}")
            return False

    return


def answer_function(question):
    # label = classify_question(question)
    # print(label)
    # if label == "greeting":
    #     response = client.chat.completions.create(
    #         model="gpt-4o-mini",
    #         messages=[
    #             {"role": "system",
    #              "content": f"Bạn là bot hỗ trợ truy cứu thông tin khách hàng, nhớ trả lời bằng giọng bình thường thân thiện"},
    #             {"role": "user", "content": question}
    #         ],
    #
    #     )
    #     return response.choices[0].message.content.strip()
    # if label == "support":
    #     response = client.chat.completions.create(
    #         model="gpt-4o-mini",
    #         messages=[
    #             {"role": "system",
    #              "content": f"Hỗ trợ thông tin cho khách hàng. "
    #                         f"Đây là các trường thông tin mà hệ thống sử dụng: {description_columns}"},
    #             {"role": "user", "content": question}
    #         ],
    #     )
    #     return response.choices[0].message.content.strip()
    # if label == "analysis":
    # Các quy tắc bổ trợ định nghĩa dưới dạng list để dễ đọc
    prompt = f"""{question}\n
    Vui lòng trả lời câu hỏi trên theo các quy tắc sau:
    1. Nếu người dùng hỏi về một trường cụ thể, hiển thị đầy đủ thông tin liên quan đến trường đó.
    2. Chuẩn hóa các cột số trong kết quả.
    3. Nếu trả về DataFrame, bắt đầu index từ 1 và loại bỏ cột 'username'.
    4. 'Tài sản' được hiểu là giá trị tài sản ròng (NAV) của khách hàng.
    5. Nếu câu hỏi yêu cầu kết quả là một con số, chỉ trả về số đó, không kèm theo DataFrame.
    6. Khi tìm kiếm theo tên, sử dụng truy vấn gần đúng trên trường 'fullname' (ví dụ: WHERE fullname LIKE '%<tên>%').
    7. Nếu câu hỏi không liên quan đến dữ liệu, chỉ trả về một lời chào dạng chuỗi văn bản.
    8. Khi tạo cột mới cho tính toán (khi phải dùng hàm AS), đổi màu cột đó khi hiển thị với hàm '
    9. Khi yêu cầu thông tin cá nhân, chỉ cung cấp các trường: 'fullname', 'date_of_birth', 'sex', 'province_name', 'district_name'.
    """

    # Gọi LLM với prompt này
    # response = st.session_state.agent.chat(prompt)
    response = pai.chat(prompt, st.session_state.cust_info, st.session_state.stock_cust_owned)

    return response


def login_page():
    """Login page for the Streamlit application."""
    st.title("AI DATA")
    with st.expander("📘 Hướng dẫn đăng nhập test (bấm để xem)", expanded=True):
        st.markdown(login_markdown, unsafe_allow_html=True)

    # Login form
    with st.form(key='login_form'):
        username = st.text_input("Username", placeholder="account test: ipa\\\\\\a.mg")
        password = st.text_input("Password", type="password", placeholder="Nhập mật khẩu")
        if not username:
            username = "ipa\\\\\\a.mg"
        # Login button
        submit_button = st.form_submit_button("Login")
        # TODO: change later to more secure way

        # Login logic
        if submit_button:
            try:
                user_details = get_info_from_username(username)

                if not user_details:
                    st.error("Không thể xác thực người dùng. Vui lòng thử lại.")

                # Unpack user details
                user_id, relation_code = user_details
                # Set session state
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.user_id = user_id
                st.session_state.relation_code = relation_code

                if load_data(user_id=user_id, relation_code=relation_code):
                    st.rerun()
                else:
                    st.error("Failed to load user wealthdata. Please try again.")

            except Exception as e:
                st.error(f"Login error: {str(e)}")


def draw_and_return_path(prompt):
    print(f"input: {prompt}")
    response = st.session_state.agent.chat(prompt)
    print(response.last_code_executed)
    print(response.error)
    chart_path = f"/home/phamson/gitlab/vnd-data-ai-cust-insight/data/chart_{uuid.uuid4().hex}.png"
    response.save(chart_path)
    print(chart_path)
    return chart_path


def sidebar_data():
    if st.session_state.df is not None:
        if 'analysis_result' not in st.session_state:
            st.session_state.analysis_result = None
        if 'analysis_response_type' not in st.session_state:
            st.session_state.analysis_response_type = None

        with st.sidebar:
            with st.expander("📘 Hướng dẫn sử dụng"):
                st.markdown(instruction_markdown, unsafe_allow_html=True)

            st.title("Tổng quan dữ liệu khách hàng của bạn")
            # Ensure 'df' exists in session state
            if 'df' in st.session_state:
                st.dataframe(st.session_state.df, use_container_width=True)
            else:
                st.write("No data available. Please load a dataset.")

            st.markdown("#### 📋 Danh sách thông tin AI đang được truy cập, bạn có thể hỏi tôi với những thông tin này")

            for group_title, fields in grouped_fields_markdown.items():
                label = f"{group_title} ({len(fields)})"
                with st.expander(label):
                    st.markdown("\n".join([f"- {f}" for f in fields]))


def sidebar_option():
    if st.session_state.df is not None:
        if 'analysis_result' not in st.session_state:
            st.session_state.analysis_result = None
        if 'analysis_response_type' not in st.session_state:
            st.session_state.analysis_response_type = None
    with st.sidebar:
        selected = option_menu(
            menu_title=None,  # The title of the menu
            options=["Thông tin chính", "Dữ liệu bot truy cập"],  # List of options
            icons=["house", "bar-chart", "gear"],
            menu_icon="cast",
            default_index=0,
            orientation="horizontal",
            styles=menu_styles
        )

        # Display different content based on user selection
        if selected == "Thông tin chính":
            with st.expander("📘 Hướng dẫn sử dụng", expanded=True):
                st.markdown(instruction_markdown, unsafe_allow_html=True)

            st.markdown("#### 📋 Danh sách thông tin AI đang được truy cập, bạn có thể hỏi tôi với những thông tin này")
            for group_title, fields in grouped_fields_markdown.items():
                label = f"{group_title} ({len(fields)})"
                with st.expander(label):
                    st.markdown("\n".join([f"- {f}" for f in fields]))

        elif selected == "Dữ liệu bot truy cập":
            tab1, tab2 = st.tabs(["table_customer_info", "table_customer_stock_own"])
            with tab1:
                st.dataframe(st.session_state.df_pai, use_container_width=True)
            with tab2:
                st.dataframe(st.session_state.symbol_stock_etf_cw_df_pai, use_container_width=True)


def report_expander():
    # ===== Nút chạy báo cáo phân tích =====
    with st.expander("📊 Báo cáo phân tích", expanded=True):
        if st.button("Báo cáo phân tích về NAV"):
            st.session_state["charts"].clear()

            prompts = [
                ("Draw chart: Tương quan giữa Nav Người Dùng Theo Nhóm Tuổi",
                 "Phân Bố Nav của khách hàng Theo Nhóm Tuổi"),
                ("Draw chart: Top 10 Người Dùng Có NAV Cao Nhất. Lấy theo trường thông tin fullname",
                 "Top 10 Người Dùng Có NAV Cao Nhất"),
                ("Draw chart: Top 10 Người Dùng Sụt Giảm NAV Mạnh Nhất (%). Lấy theo trường thông tin fullname",
                 "Top 10 Người Dùng Sụt Giảm NAV Mạnh Nhất (%)"),
                ("Draw chart: Top 10 Người Dùng Tăng Trưởng NAV Cao Nhất (%). Lấy theo trường thông tin fullname",
                 "Top 10 Người Dùng Tăng Trưởng NAV Cao Nhất (%)")
            ]

            # Tạo layout 2x2 và placeholders trước
            row1 = st.columns(2)
            row2 = st.columns(2)
            chart_slots = row1 + row2
            placeholders = [slot.container() for slot in chart_slots]

            # Vẽ từng biểu đồ tuần tự
            for i, (prompt_text, title) in enumerate(prompts):
                with placeholders[i]:
                    with st.spinner(f"⏳ Đang tạo: {title}..."):
                        chart_path = draw_and_return_path(prompt_text)
                        st.session_state["charts"].append((chart_path, title))

                        st.markdown(
                            f"<h5 style='text-align: center; padding-bottom: 6px'>{title}</h5>",
                            unsafe_allow_html=True
                        )
                        st.image(chart_path, use_container_width=True)


def process_analysis_request():
    """Process pending dataframe analysis request if any"""
    if st.session_state.analyze_df_id:
        df_id = st.session_state.analyze_df_id
        if df_data := st.session_state.dataframes.get(df_id):
            with st.chat_message("assistant"), st.spinner("Đang phân tích dữ liệu..."):
                try:
                    analysis_result = deep_analysis(df_data, st.session_state.prev_question)
                    st.markdown("### Kết quả phân tích")
                    st.markdown(analysis_result)
                except Exception as e:
                    analysis_result = f"⚠️ Lỗi khi phân tích dữ liệu: {str(e)}"
                    st.error(analysis_result)

                st.session_state.messages.append(
                    {"role": "assistant", "content": analysis_result, "msg_type": "text"})

        st.session_state.analyze_df_id = None
        st.rerun()


def display_messages():
    """Display conversation history"""
    for i, msg in enumerate(st.session_state.messages):
        with st.chat_message(msg["role"]):
            msg_type = msg['msg_type']

            if msg_type == "dataframe":
                st.dataframe(msg["content"])
                df_id = msg.get("df_id", f"df_{i}")

                if st.button("Phân tích dữ liệu này", key=f"analyze_{df_id}_{i}"):
                    st.session_state.analyze_df_id = df_id
                    st.rerun()
            elif msg_type == "img":
                st.image(msg["content"])
            else:
                st.markdown(msg["content"])


def process_user_input():
    """Handle user input and bot response"""
    if question := st.chat_input("Bạn:"):
        print(question)
        with st.chat_message("user"):
            st.markdown(question)
        st.session_state.messages.append({"role": "user", "msg_type": "text", "content": question})
        st.session_state.prev_question = question

        handle_bot_response(question)


def handle_bot_response(question):
    """Generate and display bot response"""
    with st.chat_message("assistant"), st.spinner("Đang tìm kiếm dữ liệu..."):
        response = answer_function(question)
        st.session_state.analysis_response_type = type(response)

        # Default values
        bot_answer = None
        msg_type = "text"
        df_id = None

        # Text responses (multiple types handled together)
        if isinstance(response, (NumberResponse, str, StringResponse)):
            bot_answer = response
            st.success(bot_answer)

        # DataFrame response
        elif isinstance(response, DataFrameResponse):
            df_data = response.to_dict()['value']

            if df_data.empty:
                bot_answer = "Không có"
                st.success(bot_answer)
            else:
                df_id = f"df_{len(st.session_state.messages)}"
                st.session_state.dataframes[df_id] = df_data
                bot_answer = df_data
                msg_type = "dataframe"

                st.dataframe(bot_answer)
                if st.button("Phân tích dữ liệu này", key=f"analyze_current_{df_id}"):
                    st.session_state.analyze_df_id = df_id
                    st.rerun()

        # Chart response
        elif isinstance(response, ChartResponse):
            timestamp = int(time.time())
            chart_path = f"/home/phamson/gitlab/vnd-data-ai-cust-insight/data/chart_{timestamp}.png"
            response.save(chart_path)
            bot_answer = chart_path
            msg_type = "img"
            st.image(chart_path)

        # Default/fallback response
        else:
            bot_answer = "Xin lỗi, tôi không trả lời được câu này."
            st.write(bot_answer)

        # Display code log
        with st.expander("Log code"):
            last_code = json.loads(response.to_json())["last_code_executed"]
            st.code(last_code)
            print(response.last_code_executed)
            print(response.error)

        # Create message with conditional df_id
        message = {"role": "assistant", "content": bot_answer, "msg_type": msg_type}
        if df_id:
            message["df_id"] = df_id

        st.session_state.messages.append(message)


def main_app():
    # Setup UI components
    st.markdown(
        "<h2 style='text-align: center; color:#00ffff;'>🔍 AI tìm kiếm và phân tích dữ liệu</h2>",
        unsafe_allow_html=True
    )
    sidebar_option()
    report_expander()

    # Initialize session state variables
    for key, default in {
        "charts": [], "messages": [], "prev_question": False,
        "dataframes": {}, "analyze_df_id": None
    }.items():
        if key not in st.session_state:
            st.session_state[key] = default

    # Handle dataframe analysis request (if any)
    process_analysis_request()

    # Display conversation history
    display_messages()

    # Handle new user input
    process_user_input()


def main():
    """Main application controller."""
    # Initialize session state if not exists
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'user_id' not in st.session_state:
        st.session_state.user_id = ""
    if 'password' not in st.session_state:
        st.session_state.password = ""
    if 'df' not in st.session_state:
        st.session_state.df = None
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if 'sidebar_state' not in st.session_state:
        st.session_state.sidebar_state = 'expanded'
    st.set_page_config(layout="wide")

    st.markdown(
        r"""
        <style>
        .stDeployButton {
                visibility: hidden;
            }
        </style>
        """, unsafe_allow_html=True
    )

    # Conditional rendering based on login status
    if not st.session_state.logged_in:
        login_page()
    else:
        main_app()


# Run the app
if __name__ == '__main__':
    main()
