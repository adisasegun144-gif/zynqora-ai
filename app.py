
import os
import json
import urllib.request
import urllib.error
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Strict-Transport-Security"] = "max-age=31536000"
    return response
HTML = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ZYNQORA AI</title>
<style>
body {
    background:#100d20;
    color:white;
    font-family:Arial,sans-serif;
    padding:20px;
    text-align:center;
}
h1 {color:#b99aff;}
.card {
    background:#211a38;
    padding:22px;
    margin:20px auto;
    border-radius:15px;
    max-width:500px;
}
input, textarea, select {
    width:95%;
    padding:13px;
    margin:10px 0;
    border-radius:8px;
    border:none;
    box-sizing:border-box;
}
button {
    background:#8054ed;
    color:white;
    padding:13px 22px;
    border:0;
    border-radius:8px;
    margin:8px;
    font-size:16px;
}
#result {
    background:#fff;
    color:#222;
    padding:15px;
    border-radius:8px;
    text-align:left;
    white-space:pre-wrap;
    min-height:80px;
}
</style>
</head>
<body>

<h1>ZYNQORA AI</h1>
<p>Your world of artificial intelligence</p>

<div class="card">
<h2>AI Email Generator</h2>
<p>Create professional emails in seconds.</p>

<input id="subject" placeholder="Email subject">

<textarea id="details" rows="5"
placeholder="Describe the email you want to write..."></textarea>

<select id="tone">
<option value="Professional">Professional</option>
<option value="Friendly">Friendly</option>
<option value="Formal">Formal</option>
<option value="Casual">Casual</option>
</select>

<button id="generate" onclick="generateEmail()">Generate Email</button>

<h3>Your generated email</h3>
<div id="result">Your email will appear here.</div>

<button onclick="copyEmail()">Copy Email</button>
</div>

<div class="card">
<h2>Photo to Video</h2>
<p>Turn pictures into videos.</p>
</div>

<div class="card">
<h2>Talking Photos</h2>
<p>Bring photos to life.</p>
</div>

<div class="card">
<h2>Text to Video</h2>
<p>Turn ideas into videos.</p>
</div>

<div class="card">
<h2>AI Voice Generator</h2>
<p>Turn text into speech.</p>
</div>

<p>Created by Gabriel Oluwasegunfunmi Tobi</p>

<script>
async function generateEmail() {
    const details = document.getElementById("details").value;
    const subject = document.getElementById("subject").value;
    const tone = document.getElementById("tone").value;
    const result = document.getElementById("result");
    const button = document.getElementById("generate");

    if (!details.trim()) {
        result.textContent = "Please describe the email first.";
        return;
    }

    result.textContent = "ZYNQORA AI is writing your email...";
    button.disabled = true;

    try {
        const response = await fetch("/generate-email", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({details, subject, tone})
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Email generation failed.");
        }

        result.textContent = data.email;
    } catch (error) {
        result.textContent = error.message ||
            "Something went wrong. Please try again.";
    } finally {
        button.disabled = false;
    }
}

function copyEmail() {
    const text = document.getElementById("result").textContent;
    navigator.clipboard.writeText(text)
        .then(() => alert("Email copied!"))
        .catch(() => alert("Copy failed. Please select the text."));
}
</script>

</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/generate-email", methods=["POST"])
def generate_email():
    api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        return jsonify({
            "error": "AI setup incomplete. Please check the Render API key."
        }), 500

    data = request.get_json(silent=True) or {}

    details = str(data.get("details", "")).strip()
    subject = str(data.get("subject", "")).strip()
    tone = str(data.get("tone", "Professional")).strip()

    if not details:
        return jsonify({"error": "Please enter your email details."}), 400

    if len(details) > 5000 or len(subject) > 200:
        return jsonify({"error": "Your text is too long."}), 400

    if tone not in ["Professional", "Friendly", "Formal", "Casual"]:
        tone = "Professional"

    prompt = f"""
You are the professional email-writing assistant
for an AI platform called ZYNQORA AI.

Write a complete, natural, well-structured email
based on the user's instructions.

Tone: {tone}
Subject: {subject if subject else "Choose an appropriate subject"}

User's instructions:
{details}

Requirements:
- Write a suitable subject line.
- Include an appropriate greeting.
- Write a clear and natural email.
- Include a suitable closing.
- Do not simply repeat the user's instructions.
- Do not invent facts that the user did not provide.
- Use [Your Name] where a name is needed.
- Return only the finished email.
"""

    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        "models/gemini-3.8-flash:generateContent"
    )

    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }]
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=45) as response:
            result = json.loads(response.read().decode("utf-8"))
        email = result["candidates"][0]["content"]["parts"][0]["text"]

        return jsonify({"email": email.strip()})

    except urllib.error.HTTPError as error:
        error_body = error.read().decode("utf-8", errors="replace")
        app.logger.error(
            "Google AI HTTP error %s: %s",
            error.code,
            error_body
        )

        if error.code == 429:
            return jsonify({
                "error": "AI usage limit reached. Please try again later."
            }), 429

        return jsonify({
            "error": f"Google AI error {error.code}. Check Render logs."
        }), 502

    except Exception:
        app.logger.exception("AI service request failed")
        return jsonify({
            "error": "Could not connect to the AI service. Please try again."
        }), 502
@app.route("/api/health")
def health():
    return jsonify({"status": "ZYNQORA AI online"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
