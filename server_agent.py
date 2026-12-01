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
    with open(MEMORY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_mem(data):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def ask_ai(prompt, system_instruction="Sən peşəkar server agentisən. Azərbaycan dilində qısa, dəqiq və işlək cavab ver."):
    if not client:
        return "⚠️ GEMINI_API_KEY təyin edilməyib! Terminalda açarı əlavə edib serveri yenidən başlat."
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"{system_instruction}\n\nİstifadəçi sorğusu: {prompt}",
        )
        return response.text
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
        body { font-family: Arial, sans-serif; background: #0f172a; color: #f8fafc; max-width: 850px; margin: 20px auto; padding: 15px; }
        .card { background: #1e293b; border-radius: 10px; padding: 20px; margin-bottom: 20px; border: 1px solid #334155; }
        h1 { color: #38bdf8; margin-top: 0; }
        a { color: #38bdf8; text-decoration: none; margin-right: 15px; }
        a:hover { text-decoration: underline; }
        #chat-box { height: 350px; overflow-y: auto; background: #0b1120; padding: 15px; border-radius: 8px; border: 1px solid #334155; margin-bottom: 12px; }
        .msg { margin-bottom: 12px; line-height: 1.5; white-space: pre-wrap; }
        .user { color: #4ade80; font-weight: bold; }
        .agent { color: #38bdf8; font-weight: bold; }
        .input-row { display: flex; gap: 10px; }
        input { flex: 1; padding: 12px; border-radius: 8px; border: 1px solid #475569; background: #0f172a; color: white; font-size: 15px; }
        button { padding: 12px 20px; border-radius: 8px; border: none; background: #0284c7; color: white; font-weight: bold; cursor: pointer; }
        button:hover { background: #0369a1; }
    </style>
</head>
<body>
    <div class="card">
        <h1>⚡ GÜC AGENTİ - SERVERDƏ İŞLƏYİR</h1>
        <p>Status: <b>ONLİNE ✅</b> | Server vaxtı: {{ now }}</p>
        <div>
            <a href="/status" target="_blank">/status (JSON)</a>
            <a href="/make?task=biznes sayti" target="_blank">/make?task=biznes sayti</a>
            <a href="/power" target="_blank">/power</a>
        </div>
    </div>

    <div class="card">
        <h2>💬 Agentlə Canlı Çat</h2>
        <div id="chat-box">
            {% for item in history %}
                <div class="msg"><span class="user">Sən:</span> {{ item.user }}</div>
                <div class="msg"><span class="agent">Agent:</span> {{ item.agent }}</div>
            {% endfor %}
        </div>
        <div class="input-row">
            <input type="text" id="msg-input" placeholder="Agentə əmr və ya sual yaz (məs: mənə landing page kodu yaz)..." onkeypress="if(event.key==='Enter') sendMsg()">
            <button onclick="sendMsg()">Göndər</button>
        </div>
    </div>

    <script>
        const chatBox = document.getElementById("chat-box");
        chatBox.scrollTop = chatBox.scrollHeight;

        async function sendMsg() {
            const input = document.getElementById("msg-input");
            const text = input.value.trim();
            if (!text) return;

            chatBox.innerHTML += `<div class="msg"><span class="user">Sən:</span> ${text}</div>`;
            input.value = "";
            chatBox.scrollTop = chatBox.scrollHeight;

            const loadingId = "load-" + Date.now();
            chatBox.innerHTML += `<div class="msg" id="${loadingId}"><span class="agent">Agent:</span> Düşünür...</div>`;

            try {
                const res = await fetch("/chat", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ message: text })
                });
                const data = await res.json();
                document.getElementById(loadingId).innerHTML = `<span class="agent">Agent:</span> ${data.reply}`;
            } catch (err) {
                document.getElementById(loadingId).innerHTML = `<span class="agent">Agent:</span> Bağlantı xətası!`;
            }
            chatBox.scrollTop = chatBox.scrollHeight;
        }
    </script>
</body>
</html>
"""


@app.route("/")
def home():
    m = load_mem()
    # Son 20 mesajı göstər
    return render_template_string(
        HTML_PAGE,
        now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        history=m.get("chat_history", [])[-20:],
    )


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_msg = data.get("message", "").strip()
    if not user_msg:
        return jsonify({"error": "Mesaj boş ola bilməz"}), 400

    reply = ask_ai(user_msg)

    m = load_mem()
    m.setdefault("chat_history", []).append({
        "time": str(datetime.datetime.now()),
        "user": user_msg,
        "agent": reply,
    })
    save_mem(m)

    return jsonify({"reply": reply})


@app.route("/status")
def status():
    m = load_mem()
    uptime = str(datetime.datetime.now() - START_TIME).split(".")[0]
    return jsonify({
        "agent": "GUC AGENTI v3.0 AI-ENABLED",
        "status": "isleyir",
        "ai_connected": bool(client),
        "server_time": str(datetime.datetime.now()),
        "uptime": uptime,
        "tasks_done": len(m["tasks"]),
        "chat_messages": len(m.get("chat_history", [])),
        "clients": m["clients"],
        "power": m["power"],
    })


@app.route("/make")
def make_code():
    task = request.args.get("task", "sayt")
    m = load_mem()

    prompt = f"İstifadəçi bu tapşırığı istəyir: '{task}'. Əgər kod və ya HTML istəyirsə, tam işlək kod yaz, əks halda hazır mətni ver."
    ai_output = ask_ai(prompt)

    filename = f"task_{len(m['tasks']) + 1}.txt"
    if "html" in task.lower() or "sayt" in task.lower():
        filename = f"site_{len(m['tasks']) + 1}.html"
    elif "bot" in task.lower() or "python" in task.lower():
        filename = f"bot_{len(m['tasks']) + 1}.py"

    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(ai_output)

    result = f"Tapşırıq icra olundu və yadda saxlanıldı: {filepath}"
    m["tasks"].append({
        "task": task,
        "time": str(datetime.datetime.now()),
        "file": filepath,
    })
    m["clients"] += 1
    save_mem(m)

    return jsonify({
        "yapildi": True,
        "netice": result,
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

    guc = len(istek) * 10 + 100
    return jsonify({
        "istek": istek,
        "guc_puani": guc,
        "ai_aktiv": bool(client),
        "mesaj": "Agent aktivdir və sorğuları emal edir.",
        "server": "isleyir",
    })


@app.route("/client", methods=["POST"])
def add_client():
    m = load_mem()
    m["clients"] += 1
    save_mem(m)
    return jsonify({"clients": m["clients"], "qazanc": m["clients"] * 30})


if __name__ == "__main__":
    print("⚡ GÜC AGENTİ SERVERDƏ BAŞLADI - port 5000")
    print("Brauzerdə aç: http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
