import json
import uuid
import time  # Đảm bảo có import time
import streamlit as st
from pandasai import Agent

import pandasai as pai
from streamlit_option_menu import option_menu

import app_config
from streamlit_app.service.data_api_service import get_info_from_username

from pandasai.core.response.parser import ChartResponse, NumberResponse, StringResponse, DataFrameResponse

from service.preprocess_service import data_api_to_pai_df
from service.experiment.process_service import deep_analysis
from utils.llm_utils.prompt import instruction_markdown, grouped_fields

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


def load_data(relation_code, user_id="2131309441758762"):
    with st.spinner(f"Đang tải dữ liệu cho người dùng {user_id}..."):
        try:

            df_pai, symbol_stock_etf_cw_df_pai = data_api_to_pai_df(user_id=user_id, relation_code=relation_code)
            st.session_state.symbol_stock_etf_cw_df_pai = symbol_stock_etf_cw_df_pai
            st.session_state.df_pai = df_pai
            st.session_state.agent = Agent([st.session_state.df_pai, st.session_state.symbol_stock_etf_cw_df_pai])

            return True
        except Exception as e:
            st.error(f"Không thể tải dữ liệu: {str(e)}")
            return False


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
    # Ghép question với các rule thành prompt duy nhất
    prompt = f"""{question}\n
    Vui lòng trả lời câu hỏi trên theo các quy tắc sau:
    1. Nếu người dùng hỏi về một trường cụ thể, hiển thị đầy đủ thông tin liên quan đến trường đó.
    2. Chuẩn hóa các cột số trong kết quả.
    3. Nếu trả về DataFrame, bắt đầu index từ 1 và loại bỏ cột 'username'.
    4. 'Tài sản' được hiểu là giá trị tài sản ròng (NAV) của khách hàng.
    5. Nếu câu hỏi yêu cầu kết quả là một con số, chỉ trả về số đó, không kèm theo DataFrame.
    6. Khi tìm kiếm theo tên, sử dụng truy vấn gần đúng trên trường 'fullname' (ví dụ: WHERE fullname LIKE '%<tên>%').
    7. Nếu câu hỏi không liên quan đến dữ liệu, chỉ trả về một lời chào dạng chuỗi văn bản.
    8. Khi tạo cột mới cho tính toán, hiển thị cột đó với tên dễ hiểu và kết thúc bằng dấu '*'.
    9. Khi yêu cầu thông tin cá nhân, chỉ cung cấp các trường: 'fullname', 'date_of_birth', 'sex', 'province_name', 'district_name'.
    """
    # Gọi LLM với prompt này
    response = st.session_state.agent.chat(prompt)

    return response


def login_page():
    """Login page for the Streamlit application."""
    st.title("AI DATA")
    with st.expander("📘 Hướng dẫn đăng nhập test (bấm để xem)", expanded=True):
        st.markdown("""
        🔐 Vui lòng đăng nhập bằng tài khoản UAT:<br>
        <strong>Username</strong>: <span style='font-size: 16px; font-weight: bold;'>ipa\\\\\\a.mg</span> hoặc <span style='font-size: 16px; font-weight: bold;'>ipa\\\\\\a.ae</span><br>
        <strong>Password</strong>: <em>để trống</em><br>

        - Đây là tài khoản phục vụ mục đích <strong>test dữ liệu</strong>, chứa dữ liệu người dùng của riêng user này, được team Data API tạo ra bằng cách <em>giả lập dữ liệu từ môi trường sản phẩm (prod)</em>.<br><br>
        ⚠️ <strong>Lưu ý:</strong> Dữ liệu có thể không phản ánh hoàn toàn chính xác thực tế do đây là user fake, dùng cho tính năng phân quyền khách hàng riêng của từng user theo hệ thống của VND!
        """, unsafe_allow_html=True)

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

            for group_title, fields in grouped_fields.items():
                label = f"{group_title} ({len(fields)})"
                with st.expander(label):
                    st.markdown("\n".join([f"- {f}" for f in fields]))


def sidebar_option():
    menu_styles = {
        "container": {
            "padding": "0!important",
            "background-color": "rgba(18, 18, 20, 0.85)",  # Darker black with slight transparency
            "border-radius": "8px",
            "box-shadow": "0 4px 12px rgba(0, 0, 0, 0.15)"  # Subtle shadow for depth
        },
        "icon": {
            "color": "#f0f0f0",  # Slightly off-white for better contrast
            "font-size": "16px",
            "margin-right": "8px"  # Space between icon and text
        },
        "nav-link": {
            "font-size": "14px",
            "font-weight": "400",
            "text-align": "left",
            "margin": "0",
            "padding": "10px 16px",
            "color": "#f0f0f0",
            "border-left": "3px solid transparent",  # For selected indicator
            "transition": "all 0.2s ease"  # Smooth transition for hover effects
        },
        "nav-link-selected": {
            "background-color": "rgba(55, 65, 81, 0.7)",  # Dark gray when selected
            "color": "#ffffff",
            # "border-left": "3px solid #3b82f6"  # Blue indicator for selected item
        },
        "nav-link:hover": {
            "background-color": "rgba(75, 85, 99, 0.4)",  # Pleasant hover state
            "color": "#ffffff"
        }
    }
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
            for group_title, fields in grouped_fields.items():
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


def main_app():
    st.markdown(
        "<h2 style='text-align: center; color:#00ffff;'>🔍 AI tìm kiếm và phân tích dữ liệu</h2>",
        unsafe_allow_html=True
    )
    # sidebar_option()
    sidebar_option()
    report_expander()

    if "charts" not in st.session_state:
        st.session_state.charts = []
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "prev_question" not in st.session_state:
        st.session_state.prev_question = False
    if "dataframes" not in st.session_state:
        st.session_state.dataframes = {}
    if "analyze_df_id" not in st.session_state:
        st.session_state.analyze_df_id = None

    # Kiểm tra xem có yêu cầu phân tích DataFrame không
    if st.session_state.analyze_df_id:
        df_id = st.session_state.analyze_df_id
        df_data = st.session_state.dataframes.get(df_id)
        question = st.session_state.prev_question

        if df_data is not None:
            with st.chat_message("assistant"):
                with st.spinner("Đang phân tích dữ liệu..."):
                    try:
                        analysis_result = deep_analysis(df_data, question)
                        st.markdown("### Kết quả phân tích")
                        st.markdown(analysis_result)
                        # Lưu kết quả phân tích vào messages
                        st.session_state.messages.append(
                            {"role": "assistant", "content": analysis_result, "msg_type": "text"})
                    except Exception as e:
                        error_msg = f"⚠️ Lỗi khi phân tích dữ liệu: {str(e)}"
                        st.error(error_msg)
                        st.session_state.messages.append(
                            {"role": "assistant", "content": error_msg, "msg_type": "text"})

        # Reset analyze_df_id sau khi đã phân tích
        st.session_state.analyze_df_id = None
        st.rerun()

    # Hiển thị các tin nhắn
    for i, msg in enumerate(st.session_state.messages):
        with st.chat_message(msg["role"]):
            if msg['msg_type'] == "dataframe":
                st.dataframe(msg["content"])
                # Tạo button phân tích với key duy nhất cho mỗi dataframe
                # Đảm bảo rằng df_id không bao giờ là None
                df_id = msg.get("df_id", f"df_{i}")
                if df_id is None:
                    df_id = f"df_{i}"  # Đảm bảo df_id không bao giờ là None

                # Sử dụng index i để đảm bảo key luôn duy nhất
                button_key = f"analyze_{df_id}_{i}"
                if st.button("Phân tích dữ liệu này", key=button_key):
                    st.session_state.analyze_df_id = df_id
                    st.rerun()
            elif msg['msg_type'] == "img":
                st.image(msg["content"])
            else:
                st.markdown(msg["content"])

    if question := st.chat_input("Bạn:"):
        print(question)
        # Hiển thị tin nhắn của người dùng
        with st.chat_message("user"):
            st.markdown(question)
        st.session_state.messages.append({"role": "user", "msg_type": "text", "content": question})
        st.session_state.prev_question = question

        with st.chat_message("assistant"):
            with st.spinner("Đang tìm kiếm dữ liệu..."):
                response = answer_function(question)
                st.session_state.analysis_response_type = type(response)

                if isinstance(response, NumberResponse):
                    bot_answer = response
                    msg_type = "text"
                    st.success(bot_answer)

                elif isinstance(response, str):
                    bot_answer = response
                    msg_type = "text"
                    st.success(bot_answer)

                elif isinstance(response, StringResponse):
                    bot_answer = response
                    msg_type = "text"
                    st.success(bot_answer)

                elif isinstance(response, DataFrameResponse):
                    df_data = response.to_dict()['value']
                    if df_data.empty:
                        bot_answer = "Không có"
                        st.success(bot_answer)
                        msg_type = "text"
                    else:
                        # Tạo ID duy nhất cho dataframe này
                        df_id = f"df_{len(st.session_state.messages)}"
                        # Lưu dataframe vào session state để sử dụng sau này
                        st.session_state.dataframes[df_id] = df_data

                        bot_answer = df_data
                        st.dataframe(bot_answer)
                        msg_type = "dataframe"

                        # Thêm button ngay sau khi hiển thị dataframe
                        # Đảm bảo key luôn duy nhất
                        current_button_key = f"analyze_current_{df_id}_{len(st.session_state.messages)}"
                        if st.button("Phân tích dữ liệu này", key=current_button_key):
                            st.session_state.analyze_df_id = df_id
                            st.rerun()

                elif isinstance(response, ChartResponse):
                    timestamp = int(time.time())
                    chart_path = f"/home/phamson/gitlab/vnd-data-ai-cust-insight/data/chart_{timestamp}.png"
                    response.save(chart_path)
                    bot_answer = chart_path
                    st.image(chart_path)
                    msg_type = "img"
                else:
                    bot_answer = "Xin lỗi, tôi không trả lời được câu này."
                    st.write(bot_answer)
                    msg_type = "text"

                with st.expander("Log code"):
                    # st.markdown(response.last_code_executed)
                    # st.markdown(response.to_json().get("last_code_executed"))
                    last_code = json.loads(response.to_json())["last_code_executed"]
                    st.code(last_code)
                    print(response.last_code_executed)

                    # Optionally, print the error details if needed:
                    print(response.error)
            # except Exception as e:
            #     bot_answer = f"⚠️Có lỗi: {str(e)}"
            #     st.write(bot_answer)
            #     msg_type = "text"

            # Lưu phản hồi của chatbot vào messages
            if msg_type == "dataframe":
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": bot_answer,
                    "msg_type": msg_type,
                    "df_id": df_id  # Lưu ID của dataframe để phân tích sau
                })
            else:
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": bot_answer,
                    "msg_type": msg_type
                })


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
