import time
import uuid
import streamlit as st
from service.process_service import deep_analysis

from pandasai.core.response import NumberResponse, StringResponse, DataFrameResponse, ChartResponse


def sidebar_option():
    with st.sidebar:
        # --- Hướng dẫn nhanh ---
        st.markdown(
            "<h3 style='font-size:24px; font-weight:700; line-height:1.2; margin-bottom:0.5rem;'>"
            "🧭 Hướng dẫn</h3>",
            unsafe_allow_html=True
        )
        # st.markdown(
        #     "<p style='font-size:14px; margin-top:0; margin-bottom:1rem;'>"
        #     "Các câu hỏi gợi ý."
        #     "</p>",
        #     unsafe_allow_html=True
        # )

        # --- Gợi ý nhanh dưới dạng expander ---
        suggestions = [
            "Top 10 khách hàng có NAV cao nhất",
            "Khách hàng có số dư < 10 triệu",
            "Khách hàng có tổng tài sản ròng > 1 tỷ & nắm giữ mã VND",
            "Tính cho tôi số tổng tiền mặt khách hàng nắm giữ",
            "Có ai tên Tú Anh và nav lớn hơn 1 tr không"
        ]
        with st.expander("💡 Gợi Ý Nhanh", expanded=True):
            st.markdown("""
            Bạn có thể hỏi tôi về các thông tin của khách hàng như:

            - Thông tin cá nhân
            - Giao dịch & tài sản
            - Tỉ trọng tài sản chứng khoán
            """)
        with st.expander("💡 Gợi Ý Nhanh", expanded=True):
            for idx, text in enumerate(suggestions):
                if st.button(text, key=f"sugg_{idx}"):
                    st.session_state.messages.append({"role": "user", "msg_type": "text", "content": text})
                    st.session_state.user_input = text


# def process_analysis_request():
#     """Process pending dataframe analysis request if any"""
#     if st.session_state.analyze_df_id:
#         df_id = st.session_state.analyze_df_id
#         if df_data := st.session_state.dataframes.get(df_id):
#             with st.chat_message("assistant"), st.spinner("Đang phân tích dữ liệu..."):
#                 try:
#                     analysis_result = deep_analysis(df_data, st.session_state.prev_question)
#                     st.markdown("### Kết quả phân tích")
#                     st.markdown(analysis_result)
#                 except Exception as e:
#                     analysis_result = f"⚠️ Lỗi khi phân tích dữ liệu: {str(e)}"
#                     st.error(analysis_result)
#
#                 st.session_state.messages.append(
#                     {"role": "assistant", "content": analysis_result, "msg_type": "text"})
#
#         st.session_state.analyze_df_id = None
#         st.rerun()


def display_messages():
    """Display conversation history"""
    for i, msg in enumerate(st.session_state.messages):
        with st.chat_message(msg["role"]):
            if msg["role"] == "assistant":
                with st.expander("Log code"):
                    last_code = msg["log_code"]
                    st.code(last_code)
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


def parse_response(resp):
    """
    Pure function: given an answer_function output,
    returns (content, msg_type) where:
      - content is either a str, a DataFrame, or a filepath
      - msg_type is one of "text", "dataframe", or "img"
    """
    # 1) plain text / numbers
    if isinstance(resp, (NumberResponse, str, StringResponse)):
        return str(resp), "text"

    # 2) DataFrame
    if isinstance(resp, DataFrameResponse):
        df = resp.to_dict()["value"]
        if df.empty:
            return "Không có", "text"
        return df, "dataframe"

    # 3) Chart
    if isinstance(resp, ChartResponse):
        path = f"/tmp/chart_{int(time.time())}.png"
        resp.save(path)
        return path, "img"

    # 4) fallback
    return "Xin lỗi, tôi không trả lời được câu này.", "text"
