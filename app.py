from flask import Flask, jsonify, render_template_string
from config import config

app = Flask(__name__)
app.config.from_object(config["development"])

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SecureNotes - Baseline</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background-color: #0d1117;
            color: #c9d1d9;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            margin: 0;
        }
        .card {
            background-color: #161b22;
            border: 1px solid #30363d;
            border-radius: 10px;
            padding: 32px;
            max-width: 520px;
            box-shadow: 0 8px 24px rgba(0,0,0,0.4);
        }
        h1 {
            color: #58a6ff;
            margin-top: 0;
            font-size: 1.6rem;
        }
        .badge {
            background-color: #238636;
            color: #ffffff;
            font-size: 0.8rem;
            padding: 3px 8px;
            border-radius: 12px;
            display: inline-block;
            margin-bottom: 16px;
        }
        p {
            line-height: 1.6;
        }
        ul {
            padding-left: 20px;
            line-height: 1.6;
        }
        code {
            background-color: #21262d;
            padding: 2px 6px;
            border-radius: 4px;
            color: #79c0ff;
        }
    </style>
</head>
<body>
    <div class="card">
        <span class="badge">Step 1 Complete</span>
        <h1>SecureNotes Baseline Online</h1>
        <p>Flask web server is running successfully in the local virtual environment.</p>
        <p><strong>Next milestones:</strong></p>
        <ul>
            <li>User Registration and Login (SQLite)</li>
            <li>Note Creation, Listing, and Deletion</li>
            <li>Threat Modeling and OWASP Top 10 Hardening</li>
        </ul>
    </div>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "service": "securenotes",
        "version": "0.1.0"
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)
