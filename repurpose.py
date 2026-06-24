from flask import Flask, render_template_string, request
import anthropic
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
HTML = """
<!DOCTYPE html>
<html>
<head><title>Content Repurposing Tool</title>
<style>
  body { font-family: Arial, sans-serif; max-width: 900px; margin: 40px auto; background: #f5f5f5; padding: 20px; }
  h1 { color: #2c3e50; }
  textarea { width: 100%; height: 150px; padding: 10px; border: 1px solid #ddd; border-radius: 6px; font-size: 14px; }
  button { background: #2c3e50; color: white; padding: 10px 20px; border: none; border-radius: 6px; cursor: pointer; margin-top: 10px; }
  .card { background: white; padding: 16px; border-radius: 10px; margin-bottom: 12px; border-left: 4px solid #2c3e50; }
  .platform { font-weight: bold; color: #2c3e50; margin-bottom: 8px; }
  .content { white-space: pre-wrap; font-size: 13px; }
</style>
</head>
<body>
<h1>✍️ Content Repurposing Tool</h1>
<form method="POST">
  <textarea name="script" placeholder="Paste your YouTube script here...">{{ script }}</textarea>
  <button type="submit">Repurpose Content</button>
</form>
{% if results %}
<div class="card"><div class="platform">📸 Instagram</div><div class="content">{{ results.instagram }}</div></div>
<div class="card"><div class="platform">🐦 Twitter Thread</div><div class="content">{{ results.twitter }}</div></div>
<div class="card"><div class="platform">💼 LinkedIn</div><div class="content">{{ results.linkedin }}</div></div>
<div class="card"><div class="platform">📧 Email Newsletter</div><div class="content">{{ results.email }}</div></div>
{% endif %}
</body>
</html>
"""
@app.route("/", methods=["GET", "POST"])
def index():
    results = None
    script = ""
    if request.method == "POST":
        script = request.form["script"]

        message = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1000,
            messages=[{"role": "user", "content": f"""Take this YouTube script and repurpose it into 4 formats. Return exactly in this format:
            
INSTAGRAM:
[instagram caption with hashtags ]

TWITTER:
[5 tweet thread]

LINKEDIN:
[professional post]

EMAIL:
[email newsletter]
                       
Script: {script}"""}]
        )

        response = message.content[0].text
        parts = response.split("\n\n")
        results ={
            "instagram": "",
            "twitter": "",
            "linkedin": "",
            "email": "",
        }

        current = None
        for line in response.split("\n"):
            if "INSTAGRAM" in line:
                current = "instagram"
            elif "TWITTER" in line:
                current = "twitter"
            elif "LINKEDIN" in line:
                current = "linkedin"
            elif "EMAIL" in line:
                current = "email"
            elif current:
                results[current] += line  + "\n"
    return render_template_string(HTML, results=results, script=script)

if __name__ == "__main__":
    app.run(debug=True)