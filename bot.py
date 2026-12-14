import urllib.request
import urllib.parse
import json
import time
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import os

def keep_alive():
    port = int(os.environ.get("PORT", 10000))
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.end_headers(); self.wfile.write(b"Bot alive")
        def log_message(self, *a): pass
    HTTPServer(("0.0.0.0", port), H).serve_forever()
threading.Thread(target=keep_alive, daemon=True).start()
import os

TOKEN = "9104000533:AAGboy_y9MRTkR1YurH5jIm9BXr7PeMx0ro"

def send(chat_id, text):
    text = urllib.parse.quote(text)
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage?chat_id={chat_id}&text={text}"
    urllib.request.urlopen(url, timeout=10)

def get_btc():
    url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"
    data = json.loads(urllib.request.urlopen(url, timeout=10).read())
    return data['bitcoin']['usd']

print("Signal Bot 24/7 don start...", flush=True)

last_id = 0
MY_CHAT_ID = None
last_price = None
last_check = 0

while True:
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/getUpdates?offset={last_id+1}"
        data = json.loads(urllib.request.urlopen(url, timeout=10).read())

        for update in data.get("result", []):
            last_id = update["update_id"]
            chat_id = update["message"]["chat"]["id"]
            MY_CHAT_ID = chat_id
            text = update["message"].get("text", "").lower()
            print(f"Got: {text} from {chat_id}", flush=True)

            if text == "hi":
                send(chat_id, "Hi Sir Lampard! 24/7 Signal Bot dey watch BTC for 0.5% move")
            if text == "/price":
                price = get_btc()
                send(chat_id, f"BTC now: ${price}")
                if last_price is None:
                    last_price = price

        if MY_CHAT_ID and time.time() - last_check > 60:
            price = get_btc()
            last_check = time.time()

            if last_price is None:
                last_price = price
                send(MY_CHAT_ID, f"Watch don start. BTC: ${price} - 24/7 mode ON")
            else:
                change = ((price - last_price) / last_price) * 100
                print(f"Change: {change:.2f}%", flush=True)
                if change >= 0.5:
                    send(MY_CHAT_ID, f"🚀 PUMP! BTC UP {change:.2f}% !\nOld: ${last_price}\nNow: ${price}")
                elif change <= -0.5:
                    send(MY_CHAT_ID, f"📉 DUMP! BTC DOWN {change:.2f}% !\nOld: ${last_price}\nNow: ${price}")
                last_price = price

    except Exception as e:
        print("Error:", e, flush=True)
        time.sleep(5)
    time.sleep(2)
