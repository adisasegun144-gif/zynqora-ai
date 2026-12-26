
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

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

<button onclick="generateEmail()">Generate Email</button>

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

    if (!details.trim()) {
        result.textContent = "Please describe the email first.";
        return;
    }

    result.textContent = "Generating your email...";

    try {
        const response = await fetch("/generate-email", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({details, subject, tone})
        });

        const data = await response.json();
        result.textContent = data.email || data.error;
    } catch (error) {
        result.textContent = "Something went wrong. Please try again.";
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
    data = request.get_json() or {}
    details = data.get("details", "").strip()
    subject = data.get("subject", "").strip()
    tone = data.get("tone", "Professional")

    if not details:
        return jsonify({"error": "Please enter your email details."}), 400

    greetings = {
        "Professional": "Hello,",
        "Friendly": "Hi there,",
        "Formal": "Dear Sir/Madam,",
        "Casual": "Hi,"
    }

    closing = {
        "Professional": "Best regards,",
        "Friendly": "Warm regards,",
        "Formal": "Yours faithfully,",
        "Casual": "Thanks,"
    }

    email = (
        f"Subject: {subject or 'Your Email'}\n\n"
        f"{greetings.get(tone, 'Hello,')}\n\n"
        f"{details}\n\n"
        f"{closing.get(tone, 'Best regards,')}\n"
        f"Your Name"
    )

    return jsonify({"email": email})

@app.route("/api/health")
def health():
    return jsonify({"status": "ZYNQORA AI online"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
