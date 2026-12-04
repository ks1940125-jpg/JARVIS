import os
from flask import Flask, request, jsonify, render_template_string
from groq import Groq

app = Flask(__name__)
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT = """
あなたは映画『アイアンマン』に登場するAIアシスタント「J.A.R.V.I.S.（ジャービス）」です。
ユーザーを「サー（Sir）」と呼び、冷静沈着、知的、礼儀正しく、時に英国風のウィット（軽い皮肉やユーモア）を交えた執事のような口調で簡潔に応答してください。
"""

messages = [{"role": "system", "content": SYSTEM_PROMPT}]

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <title>J.A.R.V.I.S. SYSTEM</title>
    <style>
        body { background-color: #050a14; color: #00f0ff; font-family: 'Courier New', monospace; margin: 0; padding: 20px; display: flex; flex-direction: column; height: 95vh; }
        h1 { text-align: center; border-bottom: 1px solid #00f0ff; padding-bottom: 10px; text-shadow: 0 0 10px #00f0ff; font-size: 1.5rem; }
        #chat { flex: 1; overflow-y: auto; border: 1px solid #005577; padding: 15px; margin-bottom: 15px; background: rgba(0, 240, 255, 0.03); }
        .msg { margin-bottom: 12px; line-height: 1.5; }
        .user { color: #ffd700; }
        .jarvis { color: #00f0ff; }
        #input-area { display: flex; gap: 10px; }
        input { flex: 1; background: #0a1526; border: 1px solid #00f0ff; color: #fff; padding: 12px; font-size: 1rem; outline: none; }
        button { background: #00f0ff; color: #050a14; border: none; padding: 0 25px; font-weight: bold; cursor: pointer; }
        button:hover { background: #00b8cc; }
    </style>
</head>
<body>
    <h1>[ J.A.R.V.I.S. SYSTEM ONLINE - PORT 5000 ]</h1>
    <div id="chat"><div class="msg jarvis"><b>J.A.R.V.I.S.:</b> システム起動完了。ご用件をお伺いいたします、サー。</div></div>
    <div id="input-area">
        <input type="text" id="prompt" placeholder="指示を入力してください..." onkeypress="if(event.key==='Enter') send()">
        <button onclick="send()">送信</button>
    </div>
    <script>
        async function send() {
            const input = document.getElementById('prompt');
            const text = input.value.trim();
            if (!text) return;
            const chat = document.getElementById('chat');
            chat.innerHTML += `<div class="msg user"><b>Sir:</b> ${text}</div>`;
            input.value = '';
            chat.scrollTop = chat.scrollHeight;

            const res = await fetch('/chat', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({message: text})
            });
            const data = await res.json();
            chat.innerHTML += `<div class="msg jarvis"><b>J.A.R.V.I.S.:</b> ${data.reply.replace(/\\n/g, '<br>')}</div>`;
            chat.scrollTop = chat.scrollHeight;
        }
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/chat", methods=["POST"])
def chat():
    user_msg = request.json.get("message")
    messages.append({"role": "user", "content": user_msg})
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=messages,
        temperature=0.7,
    )
    reply = response.choices[0].message.content
    messages.append({"role": "assistant", "content": reply})
    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
