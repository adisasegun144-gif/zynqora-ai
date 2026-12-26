
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>ZYNQORA AI</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            background: #100d20;
            color: white;
            font-family: Arial, sans-serif;
            text-align: center;
            padding: 25px;
        }
        h1 { color: #b99aff; font-size: 36px; }
        p { color: #ccc; }
        .card {
            background: #211a38;
            padding: 22px;
            margin: 15px auto;
            border-radius: 15px;
            max-width: 400px;
        }
        button {
            background: #8054ed;
            color: white;
            border: none;
            padding: 13px 25px;
            border-radius: 9px;
            font-size: 16px;
        }
    </style>
</head>
<body>
    <h1>ZYNQORA AI</h1>
    <p>Your world of artificial intelligence</p>

    <div class="card">
        <h2>Photo to Video</h2>
        <p>Turn your pictures into videos.</p>
        <button>Get Started</button>
    </div>

    <div class="card">
        <h2>Talking Photos</h2>
        <p>Bring your photos to life.</p>
        <button>Get Started</button>
    </div>

    <div class="card">
        <h2>Text to Video</h2>
        <p>Turn your ideas into videos.</p>
        <button>Get Started</button>
    </div>

    <div class="card">
        <h2>AI Email Generator</h2>
        <p>Create professional emails with AI.</p>
        <button>Get Started</button>
    </div>

    <div class="card">
        <h2>AI Voice Generator</h2>
        <p>Turn text into speech.</p>
        <button>Get Started</button>
    </div>

    <p>Created by Gabriel Oluwasegunfunmi Tobi</p>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/api/health")
def health():
    return jsonify({"status": "ZYNQORA AI online"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
