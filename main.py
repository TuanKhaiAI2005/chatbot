import requests
from datetime import datetime
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

# --- Hardcode API key & URL ---
API_KEY = "apf_p9nkvukmdppwaptse21udsq6"
API_URL = "https://apifreellm.com/api/v1/chat"
COOLDOWN_SECONDS = 25

app = FastAPI()

# Cho phép frontend Next.js
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://kho-store-with-chatbot.vercel.app",  # frontend deploy
        "http://localhost:3000"                        # frontend local dev
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

last_request_time = None

@app.post("/chat")
async def chat(request: Request):
    global last_request_time
    try:
        data = await request.json()
    except:
        return {"reply": "[Lỗi server: Không parse được JSON]"}

    user_msg = data.get("message", "").strip()
    if not user_msg:
        return {"reply": "[Bạn chưa nhập tin nhắn]"}

    now = datetime.now()
    if last_request_time and (now - last_request_time).total_seconds() < COOLDOWN_SECONDS:
        wait = COOLDOWN_SECONDS - (now - last_request_time).total_seconds()
        return {"reply": f"Vui lòng chờ {int(wait)} giây trước khi gửi tin nhắn tiếp theo."}

    last_request_time = now

    # Gọi API chatbot
    try:
        response = requests.post(
            API_URL,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            json={"message": user_msg},
            timeout=20
        )
        print("Status code:", response.status_code)
        print("Response text:", response.text)

        resp_json = response.json()

        # Lấy key reply từ API
        if "reply" in resp_json:
            reply = resp_json["reply"]
        elif "response" in resp_json:
            reply = resp_json["response"]
        else:
            reply = str(resp_json)

    except Exception as e:
        print("Error calling API:", e)
        reply = "[Thử lại sau nhé , hệ thống đang bị chậm do mạng hoặc các yếu tố khác]"

    return {"reply": reply}