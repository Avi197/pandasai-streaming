# import streamlit as st
# from datetime import datetime
#
# # ─── Page config & Global CSS ─────────────────────────────────────────────────
# st.set_page_config(
#     page_title="IPA Data Insight",
#     layout="wide",
#     page_icon="🔍",
#     initial_sidebar_state="auto"
# )
# st.markdown("""
# <style>
#   /* Base background & font */
#   body, .main { background-color: #1e1e2e; color: #e0e0e0; font-family: 'Inter', sans-serif; }
#   /* Header bar */
#   .header-bar {
#     background: #3b82f6;
#     padding: 1rem;
#     border-radius: 8px;
#     margin-bottom: 1rem;
#     text-align: center;
#   }
#   .header-bar h1 { color: white; margin: 0; }
#   /* Chat bubble */
#   .chat-bubble {
#     padding: 0.75rem 1rem;
#     border-radius: 16px;
#     margin: 0.5rem 0;
#     max-width: 70%;
#     box-shadow: 0 2px 6px rgba(0,0,0,0.3);
#   }
#   .chat-user {
#     background-color: #3b82f6; color: #fff; margin-left: auto;
#     border-bottom-right-radius: 4px; border-bottom-left-radius: 16px;
#   }
#   .chat-assistant {
#     background-color: #27293d; color: #e0e0e0; margin-right: auto;
#     border-bottom-left-radius: 4px; border-bottom-right-radius: 16px;
#   }
#   .chat-time {
#     font-size: 0.7rem; color: #888; margin-top: 0.25rem; text-align: right;
#   }
#   /* Reduce padding around main content */
#   .block-container { padding: 1rem 1rem 0 1rem; }
# </style>
# """, unsafe_allow_html=True)
#
#
# # ─── Sidebar ───────────────────────────────────────────────────────────────────
# def sidebar_option():
#     with st.sidebar:
#         st.markdown("### ⚙️ Settings")
#         model = st.selectbox("Model", ["o4-mini", "gpt-4", "custom"])
#         temp = st.slider("Temperature", 0.0, 1.0, 0.0, 0.05)
#         cache = st.checkbox("Enable cache", value=False)
#         if st.button("Apply"):
#             st.success("Settings applied!")  # ← hook in your pai.config.set(...)
#         st.markdown("---")
#         st.markdown("### 🕘 Recent Queries")
#         for q in st.session_state.recent_queries[:5]:
#             st.write(f"• {q}")
#
#
# # ─── DataFrame Analysis Stub ──────────────────────────────────────────────────
# def process_analysis_request():
#     # placeholder: build charts for st.session_state.analyze_df_id if set
#     pass
#
#
# # ─── Your real streaming logic goes here ──────────────────────────────────────
# def answer_function(question):
#     # Replace this stub with your:
#     # return pai.streaming_chat(question, df1, df2, stream_handler=your_handler)
#     return f"Echo: {question}  ({datetime.now().strftime('%H:%M:%S')})"
#
#
# def parse_response(resp):
#     # Mirror your real parse_response signature
#     return resp, "text"
#
#
# # ─── Chat display using CSS classes ───────────────────────────────────────────
# def display_messages():
#     for msg in st.session_state.messages:
#         role = msg["role"]
#         content = msg["content"]
#         time_str = msg.get("time", "")
#         bubble_class = "chat-user" if role == "user" else "chat-assistant"
#         avatar = "👤" if role == "user" else "🤖"
#         st.markdown(f"""
#         <div class="chat-bubble {bubble_class}">
#           <div style="display:flex; align-items:center;">
#             <div style="margin-right:0.5rem;">{avatar}</div>
#             <div style="flex-grow:1;">{content}</div>
#           </div>
#           <div class="chat-time">{time_str}</div>
#         </div>
#         """, unsafe_allow_html=True)
#
#
# # ─── Handle user input ─────────────────────────────────────────────────────────
# def process_user_input():
#     if user_input := st.chat_input("Bạn:"):
#         # record user
#         st.session_state.recent_queries.insert(0, user_input)
#         st.session_state.messages.append({
#             "role": "user",
#             "content": user_input,
#             "time": datetime.now().strftime("%H:%M")
#         })
#         # get assistant reply
#         resp = answer_function(user_input)
#         content, msg_type = parse_response(resp)
#         st.session_state.messages.append({
#             "role": "assistant",
#             "content": content,
#             "time": datetime.now().strftime("%H:%M")
#         })
#         st.rerun()
#
#
# # ─── Main App ─────────────────────────────────────────────────────────────────
# def main_app():
#     # initialize session state
#     for key, default in {
#         "recent_queries": [],
#         "messages": [],
#         "dataframes": {},
#         "analyze_df_id": None
#     }.items():
#         if key not in st.session_state:
#             st.session_state[key] = default
#
#     # header + sidebar
#     st.markdown('<div class="header-bar"><h1>🔍 AI Data Insight</h1></div>',
#                 unsafe_allow_html=True)
#     sidebar_option()
#     process_analysis_request()
#
#     # two-column layout
#     col1, col2 = st.columns((3, 1))
#     with col1:
#         display_messages()
#         process_user_input()
#     with col2:
#         st.markdown("### 📊 Analysis Panel")
#         if st.session_state.analyze_df_id:
#             df = st.session_state.dataframes[st.session_state.analyze_df_id]
#             st.line_chart(df)
#         else:
#             st.info("Select a DataFrame from chat to analyze.")
#
#
# if __name__ == "__main__":
#     main_app()

# import streamlit as st
# from streamlit.components.v1 import html
#
# # 1. Define your list of preset prompts
# presets = ["Hello, how are you?", "Tell me a joke.", "Summarize today's news."]
#
# # 2. Render the single chat input widget
# user_input = st.chat_input("You:")
#
# # 3. Render quick-fill buttons for each preset
# st.subheader("Quick-Fill Prompts")
# for preset in presets:
#     if st.button(f"Add: {preset}"):
#         # JavaScript snippet to inject the preset into the chat_input box
#         js_code = f"""
#         <script>
#         const input = parent.document.querySelector(
#             'textarea[data-testid="stChatInputTextArea"]'
#         );
#         if (input) {{
#             input.value = `{preset}`;
#             input.dispatchEvent(new Event('input', {{ bubbles: true }}));
#         }}
#         </script>
#         """
#         html(js_code)
#
# # 4. Handle submission from the chat_input as usual
# if user_input:
#     st.chat_message("user").write(user_input)
#     # ...generate and display assistant response...
