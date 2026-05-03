# Lab 2 - Ứng dụng Quản lý Ghi Chú
*Tích hợp xác thực Firebase Authentication (Email & Google Login)*

## Hướng dẫn khởi động
1. Cài đặt thư viện: `pip install -r requirements.txt`
2. Bật Backend (Terminal 1): `cd backend` rồi chạy `python -m uvicorn main:app --reload`
3. Bật Frontend (Terminal 2): `cd frontend` rồi chạy `python -m streamlit run app.py`
4. *Lưu ý trên Codespaces: Chuyển Port 8000 và 8501 sang trạng thái Public.*

**1. Tải file Keys bảo mật:**
[Link Google Drive tải Keys](https://drive.google.com/drive/folders/1vIUmR0iuYtnXmz-qCa_t_XVbBcBqcGdA?usp=drive_link)
* Đặt `firebase_credentials.json` vào thư mục `backend/`
* Đặt `secrets.toml` vào thư mục `frontend/.streamlit/`

**2. Video Demo chức năng:**
[Link Video Demo App](https://drive.google.com/file/d/10kzAxNZndD-ZiAxyJ22I0IttJ6AXNMaZ/view?usp=drive_link)