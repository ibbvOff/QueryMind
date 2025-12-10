import streamlit as st
import requests
from chat_ui import css, user_template, bot_template, format_message
import time

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="RAG Chatbot",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.write(css, unsafe_allow_html=True)

# Initialization of state
if "session_id" not in st.session_state:
    st.session_state.session_id = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []  # list[{"role": "user"/"assistant", "content": str}]

if "uploaded_files_info" not in st.session_state:
    st.session_state.uploaded_files_info = []

# Sidebar
with st.sidebar:
    st.header("Завантаж документи")
    
    # Information about the current session
    if st.session_state.session_id:
        st.success(f"Сесія активна")
        st.caption(f"ID: `{st.session_state.session_id[:8]}...`")
        
        if st.session_state.uploaded_files_info:
            st.subheader("Завантажені файли:")
            for file_info in st.session_state.uploaded_files_info:
                st.text(f"{file_info}")
    else:
        st.info("Завантажте документи для початку роботи")

    st.divider()

    uploaded_files = st.file_uploader(
        "Оберіть PDF файли",
        type=["pdf"],
        accept_multiple_files=True,
        help="Можна завантажити один або кілька PDF файлів одночасно"
    )

    col1, col2 = st.columns(2)
    
    with col1:
        process_btn = st.button("Обробити", type="primary", use_container_width=True)
    
    with col2:
        if st.button("Очистити", use_container_width=True):
            st.session_state.session_id = None
            st.session_state.chat_history = []
            st.session_state.uploaded_files_info = []
            st.rerun()

    if process_btn:
        if not uploaded_files:
            st.error("Завантаж хоч один PDF файл.")
        else:
            files = [("files", (f.name, f.read(), "application/pdf")) for f in uploaded_files]
            file_names = [f.name for f in uploaded_files]

            with st.spinner("Обробка документів... Це може зайняти деякий час."):
                try:
                    resp = requests.post(f"{API_URL}/process", files=files, timeout=300)
                    
                    if resp.status_code == 200:
                        st.session_state.session_id = resp.json()["session_id"]
                        st.session_state.chat_history = []
                        st.session_state.uploaded_files_info = file_names
                        st.success("Документи успішно оброблено! Можеш задавати питання.")
                        time.sleep(1)
                        st.rerun()
                    else:
                        error_msg = resp.text
                        try:
                            error_json = resp.json()
                            error_msg = error_json.get("detail", error_msg)
                        except:
                            pass
                        st.error(f"Помилка обробки: {error_msg}")
                except requests.exceptions.Timeout:
                    st.error("Час очікування вичерпано. Спробуйте ще раз.")
                except requests.exceptions.ConnectionError:
                    st.error("Не вдалося підключитися до сервера. Перевірте, чи запущений backend.")
                except Exception as e:
                    st.error(f"Помилка: {str(e)}")

# Main part
st.title("Інтелектуальний аналіз документів")
st.caption("Задавайте питання про зміст ваших документів")

# Displaying the chat history
if st.session_state.chat_history:
    st.subheader("Історія діалогу")
    
    # Container for the chat with scrolling
    chat_container = st.container()
    
    with chat_container:
        for idx, message in enumerate(st.session_state.chat_history):
            role = message["role"]
            content = message["content"]
            
            # Formatting the message
            formatted_content = format_message(content)
            
            if role == "user":
                st.write(
                    user_template.replace("{{MSG}}", formatted_content),
                    unsafe_allow_html=True
                )
            else:
                st.write(
                    bot_template.replace("{{MSG}}", formatted_content),
                    unsafe_allow_html=True
                )
    
    # Auto-scroll to the last message
    if len(st.session_state.chat_history) > 0:
        st.markdown(
            """
            <script>
                window.scrollTo(0, document.body.scrollHeight);
            </script>
            """,
            unsafe_allow_html=True
        )
else:
    # Greeting message
    if st.session_state.session_id:
        st.info("Привіт! Задайте питання про ваші документи.")
    else:
        st.info("Привіт! Спочатку завантажте та обробіть PDF документи в боковій панелі.")

st.divider()

# Form for entering a question
if st.session_state.session_id:
    with st.form("question_form", clear_on_submit=True):
        question = st.text_area(
            "Ваше питання:",
            placeholder="Наприклад: Що описується в документі?",
            height=100,
            help="Введіть ваше питання про документи"
        )
        
        col1, col2 = st.columns([1, 4])
        with col1:
            submit_btn = st.form_submit_button("Надіслати", type="primary", use_container_width=True)
        
        if submit_btn:
            if not question.strip():
                st.warning("Питання не може бути порожнім.")
            else:
                params = {
                    "session_id": st.session_state.session_id,
                    "question": question,
                }
                
                with st.spinner("Генерується відповідь..."):
                    try:
                        resp = requests.post(f"{API_URL}/ask", params=params, timeout=120)
                        
                        if resp.status_code == 200:
                            data = resp.json()
                            answer = data["answer"]
                            history = data.get("chat_history", [])
                            
                            # Updates the chat history with the backend
                            # The backend returns the full history, so we just replace it
                            st.session_state.chat_history = []
                            for turn in history:
                                st.session_state.chat_history.append({
                                    "role": turn["role"],
                                    "content": turn["content"]
                                })
                            
                            # Clears the form and updates the page
                            st.rerun()
                        else:
                            error_msg = resp.text
                            try:
                                error_json = resp.json()
                                error_msg = error_json.get("detail", error_msg)
                            except:
                                pass
                            st.error(f"Помилка: {error_msg}")
                    except requests.exceptions.Timeout:
                        st.error("Час очікування вичерпано. Спробуйте ще раз.")
                    except requests.exceptions.ConnectionError:
                        st.error("Не вдалося підключитися до сервера.")
                    except Exception as e:
                        st.error(f"Помилка: {str(e)}")
else:
    st.warning("Спочатку завантажте та обробіть документи в боковій панелі.")
