import os
import json
import datetime
from flask import Flask, request, jsonify, render_template_string
from google import genai

app = Flask(__name__)

# Server mühitinə uyğun qovluqlar və port
DATA_DIR = os.environ.get("DATA_DIR", ".")
OUTPUT_DIR = os.path.join(DATA_DIR, "outputs")
MEMORY_FILE = os.path.join(DATA_DIR, "agent_memory.json")
PORT = int(os.environ.get("PORT", 5000))

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

START_TIME = datetime.datetime.now(datetime.timezone.utc)

api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None


def load_mem():
    default_data = {
        "tasks": [],
        "chat_history": [],
        "orders": [],
        "revenue_azn": 0,
    }
    if not os.path.exists(MEMORY_FILE):
        save_mem(default_data)
        return default_data
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            for k, v in default_data.items():
                data.setdefault(k, v)
            return data
    except Exception:
        save_mem(default_data)
        return default_data


def save_mem(data):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def ask_ai(prompt, system_instruction="Sən biznes və kodlaşdırma üzrə peşəkar server agentisən. Azərbaycan dilində aydın, praktik və nəticəyönümlü cavab ver."):
    if not client:
        return "⚠️ GEMINI_API_KEY təyin edilməyib! Serverdə mühit dəyişənlərinə GEMINI_API_KEY əlavə et."
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"{system_instruction}\n\nSorğu: {prompt}",
        )
        return response.text or "Boş cavab qayıtdı."
    except Exception as e:
        return f"AI xətası: {str(e)}"


HTML_PAGE = """
<!DOCTYPE html>
<html lang="az">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GÜC AGENTİ — Multi-Server</title>
    <style>
        * { box-sizing: border-box; }
        body {
            font-family: "Segoe UI", Arial, sans-serif;
            background: radial-gradient(circle at top, #172554 0%, #0f172a 55%, #020617 100%);
            color: #f8fafc;
            max-width: 920px;
            margin: 24px auto;
            padding: 16px;
            min-height: 100vh;
        }
        .card {
            background: rgba(30, 41, 59, 0.94);
            border-radius: 14px;
            padding: 20px 22px;
            margin-bottom: 18px;
            border: 1px solid #334155;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.35);
        }
        .top { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }
        h1 { margin: 0; color: #38bdf8; font-size: 22px; }
        h2 { margin: 0 0 12px 0; font-size: 18px; color: #e2e8f0; }
        .badge {
            padding: 5px 12px; border-radius: 999px; font-size: 12px; font-weight: bold;
            background: rgba(34, 197, 94, 0.15); color: #4ade80; border: 1px solid rgba(74, 222, 128, 0.4);
        }
        .meta { color: #94a3b8; font-size: 13px; margin: 10px 0 14px 0; }
        .links { display: flex; flex-wrap: wrap; gap: 8px; }
        .links a {
            color: #bae6fd; background: #0f172a; border: 1px solid #334155;
            padding: 6px 11px; border-radius: 8px; text-decoration: none; font-size: 13px;
        }
        .links a:hover { border-color: #38bdf8; }
        #chat-box {
            height: 350px; overflow-y: auto; background: #090d16;
            padding: 14px; border-radius: 10px; border: 1px solid #334155; margin-bottom: 12px;
        }
        .msg { margin-bottom: 10px; padding: 10px 12px; border-radius: 10px; line-height: 1.5; white-space: pre-wrap; font-size: 14px; }
        .msg-user { background: rgba(34, 197, 94, 0.12); border-left: 3px solid #4ade80; }
        .msg-agent { background: rgba(56, 189, 248, 0.12); border-left: 3px solid #38bdf8; }
        .role-u { color: #4ade80; font-weight: bold; }
        .role-a { color: #38bdf8; font-weight: bold; }
        .row { display: flex; gap: 10px; flex-wrap: wrap; }
        input {
            flex: 1; min-width: 200px; padding: 11px 13px; border-radius: 10px;
            border: 1px solid #475569; background: #0f172a; color: #fff; font-size: 14px;
        }
        button {
            padding: 11px 16px; border-radius: 10px; border: none;
            background: #0284c7; color: #fff; font-weight: bold; cursor: pointer; font-size: 14px;
        }
        button:hover { background: #0369a1; }
        button.sec { background: #334155; }
        button.sec:hover { background: #475569; }
    </style>
</head>
<body>
    <div class="card">
        <div class="top">
            <h1>⚡ GÜC AGENTİ — MULTI-SERVER</h1>
            <span class="badge">● ONLİNE</span>
        </div>
        <div class="meta">
            Vaxt (UTC): <b>{{ now }}</b> | AI: <b>{{ "Aktiv ✅" if ai_ready else "Açar yoxdur ⚠️" }}</b> | Sifarişlər: <b>{{ orders_count }}</b> | Qeydə alınan məbləğ: <b>{{ revenue }} AZN</b>
        </div>
        <div class="links">
            <a href="/status" target="_blank">/status</a>
            <a href="/make?task=kafe ucun landing page" target="_blank">/make (Sayt)</a>
            <a href="/make?task=satis elani ve teklif" target="_blank">/make (Elan)</a>
            <a href="/power?istek=multi_server" target="_blank">/power</a>
        </div>
    </div>

    <div class="card">
        <h2>💬 Agentlə Çat</h2>
        <div id="chat-box">
            {% if history %}
                {% for item in history %}
                    <div class="msg msg-user"><span class="role-u">Sən:</span> {{ item.user }}</div>
                    <div class="msg msg-agent"><span class="role-a">Agent:</span> {{ item.agent }}</div>
                {% endfor %}
            {% else %}
                <div class="msg msg-agent"><span class="role-a">Agent:</span> Hazıram. Sayt kodu, satış mətni, bot ideyası və ya biznes planı istəyə bilərsən.</div>
            {% endif %}
        </div>
        <div class="row">
            <input type="text" id="msg-input" placeholder="Əmr və ya sual yaz..." onkeypress="if(event.key==='Enter') sendMsg()">
            <button onclick="sendMsg()">Göndər</button>
            <button class="sec" onclick="clearChat()">Təmizlə</button>
        </div>
    </div>

    <div class="card">
        <h2>💼 Sifariş / Ödəniş Qeydi</h2>
        <div class="row">
            <input type="text" id="order-service" placeholder="Xidmət (məs: 1 səhifəlik sayt)">
            <input type="number" id="order-price" placeholder="Məbləğ (AZN)" style="max-width: 160px;">
            <button onclick="addOrder()">Qeyd et</button>
        </div>
    </div>

    <script>
        const chatBox = document.getElementById("chat-box");
        chatBox.scrollTop = chatBox.scrollHeight;

        function esc(s) {
            return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
        }

        async function sendMsg() {
            const inp = document.getElementById("msg-input");
            const text = inp.value.trim();
            if (!text) return;
            inp.value = "";
            chatBox.innerHTML += `<div class="msg msg-user"><span class="role-u">Sən:</span> ${esc(text)}</div>`;
            const lid = "l_" + Date.now();
            chatBox.innerHTML += `<div class="msg msg-agent" id="${lid}"><span class="role-a">Agent:</span> Düşünür...</div>`;
            chatBox.scrollTop = chatBox.scrollHeight;

            try {
                const r = await fetch("/chat", {
                    method: "POST",
                    headers: {"Content-Type": "application/json"},
                    body: JSON.stringify({message: text})
                });
                const d = await r.json();
                document.getElementById(lid).innerHTML = `<span class="role-a">Agent:</span> ${esc(d.reply || d.error || "Cavab yoxdur")}`;
            } catch (e) {
                document.getElementById(lid).innerHTML = `<span class="role-a">Agent:</span> Bağlantı xətası`;
            }
            chatBox.scrollTop = chatBox.scrollHeight;
        }

        async function clearChat() {
            await fetch("/chat/clear", {method: "POST"});
            chatBox.innerHTML = `<div class="msg msg-agent"><span class="role-a">Agent:</span> Çat təmizləndi.</div>`;
        }

        async function addOrder() {
            const service = document.getElementById("order-service").value.trim();
            const amount = Number(document.getElementById("order-price").value || 0);
            if (!service || amount <= 0) return alert("Xidmət adını və müsbət məbləği yaz.");
            const r = await fetch("/order", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({service, amount})
            });
            const d = await r.json();
            if (d.ok) location.reload();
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
        now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
        ai_ready=bool(client),
        history=m.get("chat_history", [])[-25:],
        orders_count=len(m.get("orders", [])),
        revenue=m.get("revenue_azn", 0),
    )


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    msg = (data.get("message") or "").strip()
    if not msg:
        return jsonify({"error": "Mesaj boş ola bilməz."}), 400
    reply = ask_ai(msg)
    m = load_mem()
    m["chat_history"].append({
        "time": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "user": msg,
        "agent": reply,
    })
    save_mem(m)
    return jsonify({"reply": reply})


@app.route("/chat/clear", methods=["POST"])
def clear_chat():
    m = load_mem()
    m["chat_history"] = []
    save_mem(m)
    return jsonify({"ok": True})


@app.route("/make")
def make_code():
    task = (request.args.get("task") or "sayt").strip()
    ai_out = ask_ai(f"Bu sifariş/tapşırıq üçün hazır nəticə və ya tam işlək kod yaz: {task}")
    m = load_mem()
    idx = len(m["tasks"]) + 1
    low = task.lower()
    fname = f"site_{idx}.html" if ("html" in low or "sayt" in low) else (f"bot_{idx}.py" if ("bot" in low or "python" in low) else f"task_{idx}.txt")
    fpath = os.path.join(OUTPUT_DIR, fname)
    with open(fpath, "w", encoding="utf-8") as f:
        f.write(ai_out)
    m["tasks"].append({"task": task, "file": fpath, "time": datetime.datetime.now(datetime.timezone.utc).isoformat()})
    save_mem(m)
    return jsonify({"yapildi": True, "file": fpath, "preview": ai_out[:600], "task_sayi": len(m["tasks"])})


@app.route("/order", methods=["POST"])
def create_order():
    data = request.get_json(silent=True) or {}
    service = (data.get("service") or "").strip()
    try:
        amount = float(data.get("amount", 0))
    except Exception:
        amount = 0
    if not service or amount <= 0:
        return jsonify({"ok": False, "error": "Düzgün xidmət və məbləğ daxil et."}), 400

    m = load_mem()
    m["orders"].append({
        "service": service,
        "amount": amount,
        "time": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    })
    m["revenue_azn"] = round(m.get("revenue_azn", 0) + amount, 2)
    save_mem(m)
    return jsonify({"ok": True, "orders_count": len(m["orders"]), "revenue_azn": m["revenue_azn"]})


@app.route("/power", methods=["GET", "POST"])
def power():
    istek = request.args.get("istek") if request.method == "GET" else (request.get_json(silent=True) or {}).get("istek")
    istek = istek or "yoxlama"
    return jsonify({"istek": istek, "guc_puani": len(str(istek)) * 10 + 100, "ai_aktiv": bool(client), "server": "isleyir"})


@app.route("/status")
def status():
    m = load_mem()
    up = str(datetime.datetime.now(datetime.timezone.utc) - START_TIME).split(".")[0]
    return jsonify({
        "status": "isleyir",
        "port": PORT,
        "ai_connected": bool(client),
        "uptime_utc": up,
        "tasks_done": len(m["tasks"]),
        "orders_count": len(m["orders"]),
        "revenue_azn": m["revenue_azn"],
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT, debug=False)
