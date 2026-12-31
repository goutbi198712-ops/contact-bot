import os, json, time, urllib.request, threading
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = os.environ.get("BOT_TOKEN", "")
ADMIN = 8343086994
API = "https://api.telegram.org/bot" + TOKEN + "/"
links = {}

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Contact bot is running")
    def log_message(self, *a):
        pass

def web():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), H).serve_forever()

def call(method, data):
    req = urllib.request.Request(API + method, data=json.dumps(data).encode(), headers={"Content-Type": "application/json"})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=30).read())
    except Exception as e:
        print(e)
        return {}

def send(chat, text):
    return call("sendMessage", {"chat_id": chat, "text": text})

threading.Thread(target=web, daemon=True).start()
print("Contact bot started")
offset = 0
while True:
    try:
        d = call("getUpdates", {"offset": offset, "timeout": 20})
        for u in d.get("result", []):
            offset = u["update_id"] + 1
            msg = u.get("message")
            if not msg:
                continue
            chat = msg["chat"]["id"]
            text = msg.get("text", "")
            if chat == ADMIN and "reply_to_message" in msg:
                target = links.get(msg["reply_to_message"]["message_id"])
                if target:
                    call("copyMessage", {"chat_id": target, "from_chat_id": chat, "message_id": msg["message_id"]})
                    send(ADMIN, "Sent")
                else:
                    send(ADMIN, "User not found. Reply to the forwarded message.")
            elif text == "/start":
                if chat == ADMIN:
                    send(chat, "Welcome admin. Messages will arrive here. Reply to a message to answer.")
                else:
                    send(chat, "Welcome! Send your message here and we will reply soon.")
            elif chat != ADMIN:
                name = msg["from"].get("first_name", "")
                user = msg["from"].get("username", "")
                info = send(ADMIN, "New message from: " + name + " @" + user + " ID: " + str(chat))
                r = call("copyMessage", {"chat_id": ADMIN, "from_chat_id": chat, "message_id": msg["message_id"]})
                mid = r.get("result", {}).get("message_id")
                if mid:
                    links[mid] = chat
                send(chat, "Your message was sent. Thank you!")
    except Exception as e:
        print(e)
        time.sleep(3)
