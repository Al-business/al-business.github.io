import os
import json
import datetime
from flask import Flask, request, jsonify, render_template_string
from google import genai

app = Flask(__name__)

# Qovluq və yaddaş faylları
OUTPUT_DIR = "outputs"
MEMORY_FILE = "agent_memory.json"
os.makedirs(OUTPUT_DIR, exist_ok=True)

START_TIME = datetime.datetime.now()

# Gemini AI klienti (GEMINI_API_KEY mühit dəyişənindən oxuyur)
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None


def load_mem():
    if not os.path.exists(MEMORY_FILE):
        data = {"tasks": [], "chat_history": [], "clients": 0, "power": 100}
        save_mem(data)
        return data
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        data = {"tasks": [], "chat_history": [], "clients": 0, "power": 100}
        save_mem(data)
        return data


def save_mem(data):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def ask_ai(prompt, system_instruction="Sən peşəkar server agentisən. Azərbaycan dilində aydın, qısa və işlək cavab ver."):
    if not client:
        return "⚠️ GEMINI_API_KEY təyin edilməyib! Terminalda açarı təyin edib serveri yenidən başlat."
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"{system_instruction}\n\nİstifadəçi sorğusu: {prompt}",
        )
        return response.text or "Boş cavab qayıtdı."
    except Exception as e:
        return f"AI xətası baş verdi: {str(e)}"


HTML_PAGE = """
<!DOCTYPE html>
<html lang="az">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GÜC AGENTİ - Server & Çat</title>
    <style>
        * { box-sizing: border-box; }
        body {
            font-family: "Segoe UI", Arial, sans-serif;
            background: radial-gradient(circle at top, #172554 0%, #0f172a 55%, #020617 100%);
            color: #f8fafc;
            max-width: 900px;
            margin: 24px auto;
            padding: 16px;
            min-height: 100vh;
        }
        .card {
            background: rgba(30, 41, 59, 0.92);
            border-radius: 14px;
            padding: 20px 22px;
            margin-bottom: 20px;
            border: 1px solid #334155;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.35);
        }
        .header-top {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
        }
        h1 {
            color: #38bdf8;
            margin: 0;
            font-size: 24px;
        }
        h2 {
            color: #e2e8f0;
            margin: 0 0 12px 0;
            font-size: 18px;
        }
        .badge {
            display: inline-block;
            padding: 5px 12px;
            border-radius: 999px;
            font-size: 13px;
            font-weight: bold;
            background: rgba(34, 197, 94, 0.15);
            color: #4ade80;
            border: 1px solid rgba(74, 222, 128, 0.4);
        }
        .meta {
            color: #94a3b8;
            font-size: 14px;
            margin: 10px 0 14px 0;
        }
        .links {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }
        .links a {
            color: #bae6fd;
            background: #0f172a;
            border: 1px solid #334155;
            padding: 7px 12px;
            border-radius: 8px;
            text-decoration: none;
            font-size: 13px;
            transition: 0.2s;
        }
        .links a:hover {
            border-color: #38bdf8;
            color: #ffffff;
        }
        .quick-cmds {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-bottom: 12px;
        }
        .chip {
            background: #0f172a;
            color: #cbd5e1;
            border: 1px solid #475569;
            padding: 6px 11px;
            border-radius: 999px;
            font-size: 12px;
            cursor: pointer;
            transition: 0.15s;
        }
        .chip:hover {
            background: #0284c7;
            color: #fff;
            border-color: #0284c7;
        }
        #chat-box {
            height: 370px;
            overflow-y: auto;
            background: #090d16;
            padding: 16px;
            border-radius: 10px;
            border: 1px solid #334155;
            margin-bottom: 14px;
        }
        .msg {
            margin-bottom: 12px;
            padding: 10px 12px;
            border-radius: 10px;
            line-height: 1.5;
            white-space: pre-wrap;
            font-size: 14px;
        }
        .msg-user {
            background: rgba(34, 197, 94, 0.12);
            border-left: 3px solid #4ade80;
        }
        .msg-agent {
            background: rgba(56, 189, 248, 0.12);
            border-left: 3px solid #38bdf8;
        }
        .role-user { color: #4ade80; font-weight: bold; }
        .role-agent { color: #38bdf8; font-weight: bold; }
        .input-row {
            display: flex;
            gap: 10px;
        }
        input {
            flex: 1;
            padding: 12px 14px;
            border-radius: 10px;
            border: 1px solid #475569;
            background: #0f172a;
            color: #ffffff;
            font-size: 15px;
            outline: none;
        }
        input:focus {
            border-color: #38bdf8;
        }
        button {
            padding: 12px 18px;
            border-radius: 10px;
            border: none;
            background: #0284c7;
            color: #ffffff;
            font-weight: bold;
            cursor: pointer;
            font-size: 14px;
            transition: 0.2s;
        }
        button:hover { background: #0369a1; }
        button.secondary {
            background: #334155;
        }
        button.secondary:hover {
            background: #475569;
        }
    </style>
</head>
<body>
    <div class="card">
        <div class="header-top">
            <h1>⚡ GÜC AGENTİ — SERVER PANELİ</h1>
            <span class="badge">● ONLİNE</span>
        </div>
        <div class="meta">
            Server vaxtı: <b>{{ now }}</b> | AI statusu: <b>{{ "Aktiv ✅" if ai_ready else "Açar yoxdur ⚠️" }}</b>
        </div>
        <div class="links">
            <a href="/status" target="_blank">/status (JSON)</a>
            <a href="/make?task=biznes sayti" target="_blank">/make?task=biznes sayti</a>
            <a href="/make?task=telegram bot" target="_blank">/make?task=telegram bot</a>
            <a href="/power?istek=server_test" target="_blank">/power</a>
        </div>
    </div>

    <div class="card">
        <h2>💬 Agentlə Canlı Çat</h2>
        <div class="quick-cmds">
            <span class="chip" onclick="usePrompt('Mənə müasir dizaynlı sadə HTML landing page kodu yaz')">HTML sayt yaz</span>
            <span class="chip" onclick="usePrompt('Python-da sadə Telegram bot nümunəsi yaz')">Telegram bot yaz</span>
            <span class="chip" onclick="usePrompt('Serverdə işləyən agenti 24/7 açıq saxlamaq üçün 3 qısa məsləhət ver')">24/7 məsləhət al</span>
        </div>
        <div id="chat-box">
            {% if history %}
                {% for item in history %}
                    <div class="msg msg-user"><span class="role-user">Sən:</span> {{ item.user }}</div>
                    <div class="msg msg-agent"><span class="role-agent">Agent:</span> {{ item.agent }}</div>
                {% endfor %}
            {% else %}
                <div class="msg msg-agent"><span class="role-agent">Agent:</span> Salam! Serverdə hazıram. Mənə kod, mətn və ya ideya ilə bağlı yaza bilərsən.</div>
            {% endif %}
        </div>
        <div class="input-row">
            <input type="text" id="msg-input" placeholder="Mesajını buraya yaz..." onkeypress="if(event.key==='Enter') sendMsg()">
            <button onclick="sendMsg()">Göndər</button>
            <button class="secondary" onclick="clearChat()">Təmizlə</button>
        </div>
    </div>

    <script>
        const chatBox = document.getElementById("chat-box");
        chatBox.scrollTop = chatBox.scrollHeight;

        function usePrompt(text) {
            const input = document.getElementById("msg-input");
            input.value = text;
            input.focus();
        }

        function escapeHtml(str) {
            return str
                .replace(/&/g, "&amp;")
                .replace(/</g, "&lt;")
                .replace(/>/g, "&gt;")
                .replace(/"/g, "&quot;");
        }

        async function sendMsg() {
            const input = document.getElementById("msg-input");
            const text = input.value.trim();
            if (!text) return;

            chatBox.innerHTML += `<div class="msg msg-user"><span class="role-user">Sən:</span> ${escapeHtml(text)}</div>`;
            input.value = "";
            chatBox.scrollTop = chatBox.scrollHeight;

            const loadingId = "load-" + Date.now();
            chatBox.innerHTML += `<div class="msg msg-agent" id="${loadingId}"><span class="role-agent">Agent:</span> Düşünür...</div>`;
            chatBox.scrollTop = chatBox.scrollHeight;

            try {
                const res = await fetch("/chat", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ message: text })
                });
                const data = await res.json();
                const replyText = data.reply || data.error || "Cavab alınmadı.";
                document.getElementById(loadingId).innerHTML = `<span class="role-agent">Agent:</span> ${escapeHtml(replyText)}`;
            } catch (err) {
                document.getElementById(loadingId).innerHTML = `<span class="role-agent">Agent:</span> Bağlantı xətası baş verdi!`;
            }
            chatBox.scrollTop = chatBox.scrollHeight;
        }

        async function clearChat() {
            try {
                await fetch("/chat/clear", { method: "POST" });
                chatBox.innerHTML = `<div class="msg msg-agent"><span class="role-agent">Agent:</span> Çat tarixçəsi təmizləndi. Yeni sorğu yaza bilərsən.</div>`;
            } catch (err) {
                alert("Çatı təmizləmək mümkün olmadı.");
            }
        }
    </script>
</body>
</html>
"""


@app.route("/")
def home():
    m = load_mem()
    return render_template_string(
        HTML_PAGE,
        now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ai_ready=bool(client),
        history=m.get("chat_history", [])[-25:],
    )


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_msg = (data.get("message") or "").strip()
    if not user_msg:
        return jsonify({"error": "Mesaj boş ola bilməz."}), 400

    reply = ask_ai(user_msg)

    m = load_mem()
    m.setdefault("chat_history", []).append({
        "time": str(datetime.datetime.now()),
        "user": user_msg,
        "agent": reply,
    })
    save_mem(m)

    return jsonify({"reply": reply})


@app.route("/chat/clear", methods=["POST"])
def clear_chat():
    m = load_mem()
    m["chat_history"] = []
    save_mem(m)
    return jsonify({"ok": True, "message": "Çat tarixçəsi təmizləndi."})


@app.route("/status")
def status():
    m = load_mem()
    uptime = str(datetime.datetime.now() - START_TIME).split(".")[0]
    return jsonify({
        "agent": "GUC AGENTI v3.1",
        "status": "isleyir",
        "ai_connected": bool(client),
        "server_time": str(datetime.datetime.now()),
        "uptime": uptime,
        "tasks_done": len(m.get("tasks", [])),
        "chat_messages": len(m.get("chat_history", [])),
        "clients": m.get("clients", 0),
        "power": m.get("power", 100),
    })


@app.route("/make")
def make_code():
    task = request.args.get("task", "sayt").strip() or "sayt"
    m = load_mem()

    prompt = (
        f"İstifadəçi bu tapşırığı verir: '{task}'. "
        "Əgər kod, HTML və ya bot istəyirsə, aydın və işlək kod yaz; "
        "əks halda istifadəyə hazır, konkret nəticə ver."
    )
    ai_output = ask_ai(prompt)

    idx = len(m.get("tasks", [])) + 1
    lower_task = task.lower()
    if "html" in lower_task or "sayt" in lower_task:
        filename = f"site_{idx}.html"
    elif "bot" in lower_task or "python" in lower_task:
        filename = f"bot_{idx}.py"
    else:
        filename = f"task_{idx}.txt"

    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(ai_output)

    m.setdefault("tasks", []).append({
        "task": task,
        "time": str(datetime.datetime.now()),
        "file": filepath,
    })
    m["clients"] = m.get("clients", 0) + 1
    save_mem(m)

    return jsonify({
        "yapildi": True,
        "netice": f"Tapşırıq icra olundu və saxlanıldı: {filepath}",
        "preview": ai_output[:500],
        "task_sayi": len(m["tasks"]),
    })


@app.route("/power", methods=["GET", "POST"])
def power():
    if request.method == "GET":
        istek = request.args.get("istek", "standart yoxlama")
    else:
        data = request.get_json(silent=True) or {}
        istek = data.get("istek", "standart yoxlama")

    guc = len(str(istek)) * 10 + 100
    return jsonify({
        "istek": istek,
        "guc_puani": guc,
        "ai_aktiv": bool(client),
        "mesaj": "Agent aktivdir və sorğuları qəbul edir.",
        "server": "isleyir",
    })


@app.route("/client", methods=["POST"])
def add_client():
    m = load_mem()
    m["clients"] = m.get("clients", 0) + 1
    save_mem(m)
    return jsonify({"clients": m["clients"], "qazanc": m["clients"] * 30})


if __name__ == "__main__":
    print("⚡ GÜC AGENTİ SERVERDƏ BAŞLADI — port 5000")
    print("Brauzerdə aç: http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
