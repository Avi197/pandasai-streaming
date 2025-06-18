# from streamlit_app_v3 import answer_function
from pandasai_custom import pandasai_streaming

def answer_function(question):
    # prompt = f"""{question}\n{instruction_prompt}"""
    placeholder = st.empty()
    full_text = ""

    def handle_chunk(chunk: str):
        nonlocal full_text
        full_text += chunk
        # overwrite the placeholder with the growing text
        # placeholder.markdown(full_text)

    # Gọi LLM với prompt này
    # response = pai.streaming_chat(prompt, st.session_state.cust_info, st.session_state.stock_cust_owned,
    #                               stream_handler=handle_chunk)

    return response


answer_function("Top 10 khách hàng có NAV cao nhất")
