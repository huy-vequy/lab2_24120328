from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import firebase_admin
from firebase_admin import credentials, firestore, auth
import datetime
import os

FIREBASE_WEB_API_KEY = "AIzaSyBpvSBsAf46YuynNNpF3oPQQdm13QHbOW8"
FIREBASE_AUTH_DOMAIN = "lab2-f64c1.firebaseapp.com"

cred_path = os.path.join(os.path.dirname(__file__), "firebase_credentials.json")
try:
    if not firebase_admin._apps:
        cred = credentials.Certificate(cred_path)
        firebase_admin.initialize_app(cred)
    db = firestore.client()
except Exception as e:
    print(f"Lỗi khởi tạo Firebase: {e}")

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class NoteCreate(BaseModel):
    content: str

class GoogleAuthRequest(BaseModel):
    id_token: str

def verify_token(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token không hợp lệ")
    token = authorization.split(" ")[1]
    try:
        return auth.verify_id_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Xác thực thất bại")

@app.post("/auth/google")
def google_login_verify(req: GoogleAuthRequest):
    try:
        decoded_token = auth.verify_id_token(req.id_token)
        return {"idToken": req.id_token, "email": decoded_token.get("email")}
    except Exception as e:
        print(f"\n🔥 LỖI XÁC THỰC TOKEN TỪ GOOGLE: {e}\n")
        raise HTTPException(status_code=401, detail="Token Google không hợp lệ")

@app.get("/auth/google/login", response_class=HTMLResponse)
def google_login_page():
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head><title>Chuyển hướng Google...</title></head>
    <body style="text-align: center; padding-top: 50px; font-family: Arial, sans-serif;">
        <h2>Bảo mật trình duyệt yêu cầu xác nhận</h2>
        <p>Vui lòng bấm nút bên dưới để mở cửa sổ đăng nhập Google an toàn.</p>
        <button id="loginBtn" style="padding: 12px 24px; font-size: 16px; background-color: #4285F4; color: white; border: none; border-radius: 5px; cursor: pointer; font-weight: bold;">
            Mở cửa sổ Đăng nhập Google
        </button>
        <div id="error-msg" style="color: red; margin-top: 20px; font-weight: bold;"></div>
        <script type="module">
            import {{ initializeApp }} from "https://www.gstatic.com/firebasejs/10.7.1/firebase-app.js";
            import {{ getAuth, signInWithPopup, GoogleAuthProvider }} from "https://www.gstatic.com/firebasejs/10.7.1/firebase-auth.js";
            
            const firebaseConfig = {{
                apiKey: "{FIREBASE_WEB_API_KEY}",
                authDomain: "{FIREBASE_AUTH_DOMAIN}"
            }};
            const app = initializeApp(firebaseConfig);
            const auth = getAuth(app);
            const provider = new GoogleAuthProvider();
            
            document.getElementById('loginBtn').addEventListener('click', function() {{
                signInWithPopup(auth, provider).then((result) => {{
                    result.user.getIdToken().then((token) => {{
                        window.location.href = "http://localhost:8501/?id_token=" + token;
                    }});
                }}).catch((error) => {{
                    document.getElementById('error-msg').innerText = "Lỗi: " + error.message;
                }});
            }});
        </script>
    </body>
    </html>
    """
    return html_content

@app.get("/health")
def health():
    return {"status": "Backend đang chạy tốt!"}

@app.post("/notes")
def add_note(note: NoteCreate, user: dict = Depends(verify_token)):
    doc_ref = db.collection("notes").document()
    data = {"id": doc_ref.id, "uid": user['uid'], "content": note.content, "timestamp": datetime.datetime.now().isoformat()}
    doc_ref.set(data)
    return {"status": "success", "data": data}

@app.get("/notes")
def list_notes(user: dict = Depends(verify_token)):
    docs = db.collection("notes").where("uid", "==", user['uid']).stream()
    notes = [doc.to_dict() for doc in docs]
    notes.sort(key=lambda x: x['timestamp'], reverse=True)
    return {"notes": notes}