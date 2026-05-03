import streamlit as st
import requests

FIREBASE_API_KEY = "AIzaSyBpvSBsAf46YuynNNpF3oPQQdm13QHbOW8"
BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="App Ghi Chú", layout="wide")

if "token" not in st.session_state:
    st.session_state.token = None
if "user_email" not in st.session_state:
    st.session_state.user_email = None

def handle_google_login_callback():
    if st.session_state.token:
        return
    params = st.query_params
    raw_token = params.get("id_token")
    if raw_token:
        id_token = raw_token[0] if isinstance(raw_token, list) else raw_token
        try:
            res = requests.post(f"{BACKEND_URL}/auth/google", json={"id_token": id_token})
            if res.status_code == 200:
                data = res.json()
                st.session_state.token = data["idToken"]
                st.session_state.user_email = data.get("email", "Người dùng Google")
                st.query_params.clear()
                st.rerun()
            else:
                st.error("Lỗi xác thực Google từ Backend.")
                st.query_params.clear()
        except Exception as e:
            st.error(f"Lỗi: {e}")
            st.query_params.clear()

handle_google_login_callback()

with st.sidebar:
    st.title("🔐 Xác thực")
    if not st.session_state.token:
        email = st.text_input("Email")
        password = st.text_input("Mật khẩu", type="password")
        if st.button("Đăng nhập Email"):
            url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FIREBASE_API_KEY}"
            res = requests.post(url, json={"email": email, "password": password, "returnSecureToken": True})
            if res.status_code == 200:
                data = res.json()
                st.session_state.token = data['idToken']
                st.session_state.user_email = data['email']
                st.success("Đăng nhập thành công!")
                st.rerun()
            else:
                st.error("Sai tài khoản/mật khẩu.")
        
        st.markdown("---")
        st.markdown("### Hoặc")
        
        try:
            google_login_url = dict(st.secrets["google-login"])["google-url"]
            st.markdown(
                f'''
                <a href="{google_login_url}" target="_self" style="
                    display: inline-block;
                    width: 100%;
                    text-align: center;
                    padding: 0.6rem 1rem;
                    background-color: white;
                    color: black;
                    text-decoration: none;
                    border-radius: 0.5rem;
                    border: 1px solid #ddd;
                    font-weight: 600;
                ">
                    Đăng nhập với Google
                </a>
                ''',
                unsafe_allow_html=True,
            )
        except:
            st.info("Chưa cấu hình Google-login trong file secrets.toml")

    else:
        st.write(f"User: **{st.session_state.user_email}**")
        if st.button("Đăng xuất"):
            st.session_state.token = None
            st.session_state.user_email = None
            st.query_params.clear()
            st.rerun()

st.title("📝 Quản lý Ghi chú")

if not st.session_state.token:
    st.info("Đăng nhập ở thanh bên để tiếp tục.")
else:
    headers = {"Authorization": f"Bearer {st.session_state.token}"}
    tab1, tab2 = st.tabs(["➕ Thêm mới", "📜 Danh sách"])
    
    with tab1:
        note_content = st.text_area("Nội dung ghi chú:")
        if st.button("Lưu ghi chú"):
            if note_content.strip():
                res = requests.post(f"{BACKEND_URL}/notes", json={"content": note_content}, headers=headers)
                if res.status_code == 200:
                    st.success("Đã lưu vào Database!")
            else:
                st.warning("Chưa nhập nội dung kìa.")
                
    with tab2:
        if st.button("Làm mới"):
            res = requests.get(f"{BACKEND_URL}/notes", headers=headers)
            if res.status_code == 200:
                notes = res.json().get("notes", [])
                for n in notes:
                    with st.expander(f"📌 {n['timestamp'][:16]}"):
                        st.write(n['content'])