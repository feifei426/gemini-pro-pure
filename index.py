import os
import json
import requests
from flask import Flask, request

app = Flask(__name__)

# 从 Vercel 密码箱读取你的真资产
TOKEN = os.environ.get('TELEGRAM_TOKEN')
GEMINI_KEY = os.environ.get('GEMINI_API_KEY')

@app.route('/', methods=['POST', 'GET'])
def index():
    if request.method == 'POST':
        try:
            payload = request.get_json()
            if not payload or 'message' not in payload:
                return 'OK'
            
            chat_id = payload['message']['chat']['id']
            text = payload['message'].get('text', '')

            if text.startswith('/start'):
                reply_text = "你好！我是你的专属 Gemini Pro 助理，已经成功通电！请随时向我发送消息。"
            elif text:
                # 调用谷歌官方 Gemini API 接口
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={GEMINI_KEY}"
                headers = {'Content-Type': 'application/json'}
                data = {"contents": [{"parts": [{"text": text}]}]}
                
                res = requests.post(url, headers=headers, json=data)
                res_json = res.json()
                
                try:
                    reply_text = res_json['candidates'][0]['content']['parts'][0]['text']
                except Exception:
                    reply_text = "核心收到了消息，但调取 Gemini 密钥时出错，请检查 Vercel 里的 GEMINI_API_KEY 是否填错。"
            else:
                return 'OK'

            # 消息回传给你的手机 Telegram
            tg_url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
            requests.post(tg_url, json={'chat_id': chat_id, 'text': reply_text})
            
        except Exception as e:
            print(e)
        return 'OK'
    return '服务器运行正常！'
