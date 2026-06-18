"""
webhook_server.py
─────────────────────────────────────────
트레이딩뷰 → 텔레그램 채널 신호 봇 서버
기존 Elon 봇과 별개로 동작 (다른 봇 토큰 + 채널)

[환경 변수 (Railway에 추가 필요)]
- SIGNAL_BOT_TOKEN: 알람봇 토큰
- SIGNAL_CHAT_ID: 알람 채널 ID (-100으로 시작)
─────────────────────────────────────────
"""

import os
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

BOT_TOKEN = os.environ.get("SIGNAL_BOT_TOKEN", "")
CHAT_ID   = os.environ.get("SIGNAL_CHAT_ID",   "")


def send_telegram(message: str):
    if not BOT_TOKEN or not CHAT_ID:
        print("⚠️ SIGNAL_BOT_TOKEN 또는 SIGNAL_CHAT_ID 환경변수 누락")
        return {"ok": False, "error": "환경변수 누락"}

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": message, "parse_mode": "HTML"}
    try:
        resp = requests.post(url, data=data, timeout=10)
        return resp.json()
    except Exception as e:
        print(f"❌ 텔레그램 전송 오류: {e}")
        return {"ok": False, "error": str(e)}


@app.route("/", methods=["GET"])
def health():
    return jsonify({
        "status": "running",
        "service": "BDW Signal Bot",
        "token_set": bool(BOT_TOKEN),
        "chat_set": bool(CHAT_ID)
    }), 200


@app.route("/test", methods=["GET"])
def test():
    result = send_telegram("🧪 테스트 메시지입니다!\n웹훅 서버가 정상 작동 중입니다 ✅")
    return jsonify(result), 200


@app.route("/webhook", methods=["POST"])
def webhook():
    if request.is_json:
        data = request.json
        message = data.get("message", "")
        if not message:
            signal    = data.get("signal",    "")
            ticker    = data.get("ticker",    "")
            timeframe = data.get("timeframe", "")
            price     = data.get("price",     "")
            if signal and ticker:
                message = f"{signal}\n👉종목: {ticker}\n⏰타임프레임: {timeframe}\n💰현재가: {price}"
    else:
        message = request.data.decode("utf-8")

    if not message:
        return jsonify({"error": "No message"}), 400

    result = send_telegram(message)

    if result.get("ok"):
        print(f"✅ 전송 성공: {message[:50]}...")
        return jsonify({"status": "ok"}), 200
    else:
        print(f"❌ 전송 실패: {result}")
        return jsonify({"status": "error", "detail": result}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print("=" * 50)
    print(f"🚀 BDW Signal Bot 서버 시작")
    print(f"📡 포트: {port}")
    print(f"🔑 BOT_TOKEN 설정: {'✅' if BOT_TOKEN else '❌'}")
    print(f"💬 CHAT_ID 설정: {'✅' if CHAT_ID else '❌'}")
    print("=" * 50)
    app.run(host="0.0.0.0", port=port, debug=False)
