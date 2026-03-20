from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
from groq import Groq
from collections import defaultdict
from datetime import datetime, timedelta

load_dotenv()

app = FastAPI()

# ✅ CORS (QUAN TRỌNG NHẤT)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # sau này có thể đổi thành domain frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ================= RATE LIMIT CONFIG =================
RATE_LIMIT = 5
TIME_WINDOW = 10

user_requests = defaultdict(list)

# ================= CHAT API =================
@app.post("/chat")
async def chat(request: Request):
    data = await request.json()
    user_msg = data.get("message", "").strip()

    if not user_msg:
        return {"reply": "[Bạn chưa nhập tin nhắn]"}

    # ===== LẤY IP USER =====
    user_ip = request.client.host
    now = datetime.now()

    # ===== DỌN REQUEST CŨ =====
    user_requests[user_ip] = [
        t for t in user_requests[user_ip]
        if now - t < timedelta(seconds=TIME_WINDOW)
    ]

    # ===== CHECK LIMIT =====
    if len(user_requests[user_ip]) >= RATE_LIMIT:
        return {
            "reply": "Bạn gửi quá nhanh 😅, vui lòng đợi vài giây!"
        }

    user_requests[user_ip].append(now)

    # ===== GỌI AI =====
    try:
        response = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[
                {"role": "user", "content": user_msg}
            ]
        )

        reply = response.choices[0].message.content

    except Exception as e:
        print("Error:", e)
        reply = "[Hệ thống đang bận, thử lại sau nhé 😢]"

    return {"reply": reply}