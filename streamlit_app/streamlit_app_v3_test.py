import json
import traceback
import streamlit as st

from pandasai_custom import pandasai_streaming as pai

from service.data_api_service import get_info_from_username
from service.experiment.process_service import client
from streamlit_service import display_messages, sidebar_option, parse_response
from streamlit_utils.streamlit_markdown import login_markdown
from utils.llm_utils.prompt import instruction_prompt

from db_source import engine
from db_source.db_service import api_data_to_db, get_db_today
from db_source.sql import UserLoginTracker


def on_user_login(sale_id: str, relation_code: str):
    user_login_tracker = UserLoginTracker()
    with st.spinner(
            f"Đang tải dữ liệu cho người dùng {sale_id}...<br>"
            "Lần đầu đăng nhập của ngày sẽ lâu một chút"
    ):
        with engine.begin() as conn:
            today = get_db_today(conn)
            if not user_login_tracker.should_fetch(conn, sale_id, relation_code, today):
                st.write("Dữ liệu đã được cập nhật")
                print(f"↩️ Sale {sale_id} already fetched on {today}; skipping.")
                return True
            try:
                api_data_to_db(sale_id, relation_code, engine)
                user_login_tracker.mark_fetched(conn, sale_id, relation_code, today)
                st.write("Dữ liệu đã được cập nhật")
                print(f"✅ Pulled & upserted data for sale {sale_id} on {today}")
                return True
            except Exception as e:
                traceback.print_exc()
                return False


def load_data():
    with st.spinner():
        try:
            st.session_state.cust_info = pai.load("data-ai/sale-cust-info")
            st.session_state.stock_cust_owned = pai.load("data-ai/stock-data")
        except Exception as e:
            st.error(f"Không thể tải dữ liệu: {str(e)}")
            return False
    return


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
                sale_id, relation_code = user_details
                # Set session state
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.sale_id = sale_id
                st.session_state.relation_code = relation_code

                if on_user_login(sale_id=sale_id, relation_code=relation_code):
                    load_data()
                    st.rerun()
                else:
                    st.error("Failed to load user wealthdata. Please try again.")

            except Exception as e:
                st.error(f"Login error: {str(e)}")


def process_user_input():
    """Handle user input and bot response"""
    # Luôn hiển thị chat input trước
    chat_input_placeholder = st.empty()
    question = chat_input_placeholder.chat_input("Hỏi thông tin")
    # st.rerun()
    # Check if we have a suggested question from sidebar button click
    if "user_input" in st.session_state and st.session_state.user_input:
        suggested_question = st.session_state.user_input
        st.session_state.user_input = ""
        handle_bot_response(suggested_question)
    # Check for normal chat input
    elif question:
        with st.chat_message("user"):
            st.write(question)

        st.session_state.messages.append({"role": "user", "msg_type": "text", "content": question})
        handle_bot_response(question)


def answer_function(question):
    prompt = f"""{question}\n{instruction_prompt}"""
    placeholder = st.empty()
    full_text = ""

    def handle_chunk(chunk: str):
        nonlocal full_text
        full_text += chunk
        # overwrite the placeholder with the growing text
        placeholder.markdown(full_text)

    # Gọi LLM với prompt này
    response = pai.streaming_chat(
        prompt,
        st.session_state.cust_info,
        st.session_state.stock_cust_owned,
        stream_handler=handle_chunk
    )
    placeholder.empty()
    # with st.expander("🔍 Generated code"):
    #     st.code(full_text, language="python")

    return response


def process_analysis_request():
    """Process dataframe analysis request if one exists"""
    if st.session_state.get("analyze_df_id"):
        df_id = st.session_state.analyze_df_id
        df = st.session_state.dataframes.get(df_id)

        if df is not None:
            # Get the original question that generated this dataframe if available
            source_question = st.session_state.get("analysis_source_question", "")

            # Create a detailed prompt for LLM analysis
            # analysis_question = f"Phân tích chi tiết dataframe này (kết quả từ câu hỏi: '{source_question}'). Trình bày các insight chính và khuyến nghị:"

            # Add the analysis request to messages
            # with st.chat_message("user"):
            #     st.write("🔍 Yêu cầu phân tích dữ liệu")

            # st.session_state.messages.append({
            #     "role": "user",
            #     "msg_type": "text",
            #     "content": analysis_question,
            #     "related_df_id": df_id
            # })

            # Reset the analyze_df_id to prevent repeated analysis
            st.session_state.analyze_df_id = None
            st.session_state.analysis_source_question = None

            # Forward to LLM for analysis with the dataframe context
            with st.chat_message("assistant"), st.spinner("Đang phân tích dữ liệu..."):
                response = deep_analysis(source_question, df)
                msg = {
                    "role": "assistant",
                    "content": response,
                    "msg_type": "text",
                    "log_code": "",
                    # "is_analysis": True,
                    # "analysis_of": df_id

                }
                st.session_state.messages.append(msg)
                st.rerun()


def deep_analysis(prev_question, dataframe):
    try:
        # Convert query result to a string if it's not already
        if not isinstance(dataframe, str):
            dataframe_input = str(dataframe)

        # Call OpenAI API
        completion = client.chat.completions.create(
            model="gpt-3.5-turbo",  # Use the most advanced model available
            messages=[
                # {
                #     "role": "system",
                #     "content": (
                #         "Bạn là một chuyên gia phân tích dữ liệu. "
                #         "Luôn trình bày bằng tiếng Việt, ngắn gọn, dễ hiểu"
                #     )
                # },
                {
                    "role": "user",
                    "content": (
                        "Dataframe này là dữ liệu dạng customer360 của khách hàng của công ty chứng khoán"
                        f"Phân tích chi tiết dataframe này (kết quả từ câu hỏi: {prev_question}"
                        f"Thông tin dataframe\n {dataframe_input}\n\n"
                        f"Hãy trình bày các insight chính và khuyến nghị"
                        # "Hãy phân tích và trả lời:\n"
                        # "1. Những insight đáng chú ý trong dữ liệu này là gì? Có thể chi tiết một chút\n"
                        # "2. Có mối tương quan, xu hướng hoặc ngoại lệ nào nổi bật không? Nếu có tương quan xu hướng, hãy phân tích thêm\n"
                        # "👉 Trình bày bằng tiếng Việt, ngắn gọn, rõ ràng, dùng bullet nếu hợp lý.\n"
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


def handle_bot_response(question):
    """Generate & display bot response, using parse_response as pure logic."""
    with st.chat_message("assistant"), st.spinner("Loading"):
        # question = "Top 10 nguoi co nav cao nhat"
        resp = answer_function(question)
        st.session_state.analysis_response_type = type(resp)

        content, msg_type = parse_response(resp)

        df_id = None
        if msg_type == "text":
            st.success(content)

        elif msg_type == "dataframe":
            # give it a unique ID for later analysis
            df_id = f"df_{len(st.session_state.messages)}"
            st.session_state.dataframes[df_id] = content
            st.dataframe(content)
            button_container = st.container()
            with button_container:
                # Add a button with a descriptive key that's unique for each dataframe
                if st.button("Phân tích dữ liệu này", key=f"analyze_btn_{df_id}"):
                    # Store the dataframe ID for analysis in session state
                    st.session_state.analyze_df_id = df_id
                    # Also store a reference to the question that generated this dataframe
                    st.session_state.analysis_source_question = question
                    st.rerun()

        elif msg_type == "img":
            st.image(content)
        last_code = json.loads(resp.to_json())["last_code_executed"]

        msg = {
            "role": "assistant",
            "content": content,
            "msg_type": msg_type,
            "log_code": last_code
        }
        if df_id:
            msg["df_id"] = df_id
        st.session_state.messages.append(msg)
    st.rerun()


def main_app():
    # Setup UI components
    st.markdown(
        "<h3 style='text-align: center'>Tôi hỗ trợ được gì cho bạn</h3>",
        unsafe_allow_html=True
    )
    sidebar_option()
    # report_expander()

    # Initialize session state variables
    for key, default in {
        "charts": [], "messages": [], "prev_question": False,
        "dataframes": {}, "analyze_df_id": None, "user_input": "",
        "analysis_source_question": None
    }.items():
        if key not in st.session_state:
            st.session_state[key] = default

    # Handle dataframe an   alysis request (if any)
    process_analysis_request()
    # Display conversation history
    display_messages()
    # Handle new user input
    process_user_input()

    # Ensure the app actually reruns when a suggestion is clicked by checking for it
    if st.session_state.get("user_input"):
        st.rerun()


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
                  /* expanded sidebar */
          div[data-testid="stSidebar"][aria-expanded="true"] > div:first-child {
              width: 15rem !important;
          }
          /* collapsed sidebar */
          div[data-testid="stSidebar"][aria-expanded="false"] > div:first-child {
              width: 4rem !important;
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
