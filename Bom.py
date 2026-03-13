import os
import time
import requests
from flask import Flask
from threading import Thread

# --- CẤU HÌNH ---
# Bạn hãy cài đặt các biến này trên Dashboard của Render (Environment Variables)
TOKEN = os.getenv("ROBLOX_TOKEN")
WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK")
TARGET_ID = os.getenv("TARGET_USER_ID") # ID của người bạn muốn theo dõi

app = Flask(__name__)

# Memory của hệ thống
memory = {
    "last_status": "Unknown",
    "check_count": 0,
    "start_time": time.ctime()
}

@app.route('/')
def home():
    return f"🚀 Mắt Thần đang hoạt động!<br>Đã check: {memory['check_count']} lần.<br>Trạng thái cuối: {memory['last_status']}"

# --- LỆNH RESET MEMORY ---
@app.route('/reset')
def reset():
    global memory
    memory["last_status"] = "Unknown"
    memory["check_count"] = 0
    memory["start_time"] = time.ctime()
    
    # Báo về Discord
    payload = {"content": "🧹 **Hệ thống đã Reset!** Dữ liệu theo dõi đã được làm mới."}
    requests.post(WEBHOOK_URL, json=payload)
    
    return "✅ Memory đã được reset thành công!"

# --- LOGIC THEO DÕI ---
def monitor():
    global memory
    print("Bot bắt đầu theo dõi...")
    while True:
        try:
            # Ở đây bạn sẽ thêm đoạn code API Roblox của bạn vào
            # Ví dụ minh họa:
            memory["check_count"] += 1
            
            # Cập nhật status vào memory để xem qua web
            # memory["last_status"] = current_roblox_status
            
            time.sleep(60) # Kiểm tra mỗi 60 giây
        except Exception as e:
            print(f"Lỗi: {e}")
            time.sleep(20)

# --- PHẦN GIỮ CHO RENDER LUÔN CHẠY (WIRE) ---
def run_web():
    # Render yêu cầu port 8080 hoặc port từ biến môi trường
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

if __name__ == "__main__":
    # Chạy Web Server ở luồng phụ (để Render không tắt app)
    t = Thread(target=run_web)
    t.daemon = True
    t.start()
    
    # Chạy Logic chính ở luồng chính
    monitor()
  
