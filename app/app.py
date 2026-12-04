from flask import Flask, request, redirect, url_for, render_template_string
import os
from datetime import datetime, timezone

app = Flask(__name__)
tickets = []

PAGE = '''
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>CampusHelp</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 850px; margin: 40px auto; padding: 0 18px; background: #f5f7fb; color: #182235; }
    header, section { background: white; padding: 22px; margin-bottom: 18px; border-radius: 12px; }
    input, textarea { display: block; width: 100%; box-sizing: border-box; padding: 10px; margin: 8px 0 14px; }
    button { background: #155eef; color: white; border: 0; padding: 11px 18px; border-radius: 6px; cursor: pointer; }
    li { margin: 12px 0; }
    .muted { color: #667085; }
  </style>
</head>
<body>
<header>
  <h1>CampusHelp</h1>
  <p class="muted">Student IT Support Request Management</p>
</header>
<section>
  <h2>Submit a support request</h2>
  <form method="post" action="/tickets">
    <label>Student name</label><input name="student" required maxlength="80">
    <label>Email</label><input name="email" type="email" required maxlength="120">
    <label>Issue title</label><input name="title" required maxlength="120">
    <label>Description</label><textarea name="description" required maxlength="1000" rows="4"></textarea>
    <button type="submit">Submit request</button>
  </form>
</section>
<section>
  <h2>Submitted requests ({{ tickets|length }})</h2>
  {% if tickets %}
    <ol>{% for t in tickets %}
      <li><strong>{{ t.title }}</strong> — {{ t.student }}<br>
      <span class="muted">{{ t.description }} | {{ t.created }}</span></li>
    {% endfor %}</ol>
  {% else %}
    <p class="muted">No requests have been submitted yet.</p>
  {% endif %}
</section>
</body>
</html>
'''

@app.get("/")
def home():
    return render_template_string(PAGE, tickets=tickets)

@app.post("/tickets")
def create_ticket():
    ticket = {
        "student": request.form.get("student", "").strip(),
        "email": request.form.get("email", "").strip(),
        "title": request.form.get("title", "").strip(),
        "description": request.form.get("description", "").strip(),
    }
    limits = {"student": 80, "email": 120, "title": 120, "description": 1000}
    if any(not value or len(value) > limits[field] for field, value in ticket.items()):
        return {"error": "All fields are required and must be within their length limits."}, 400
    if "@" not in ticket["email"] or any(character.isspace() for character in ticket["email"]):
        return {"error": "A valid email address is required."}, 400

    tickets.append({
        **ticket,
        "created": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    })
    return redirect(url_for("home"))

@app.get("/health")
def health():
    return {"status": "healthy", "application": "CampusHelp"}, 200

if __name__ == "__main__":
    app.run(
        host=os.environ.get("HOST", "0.0.0.0"),
        port=int(os.environ.get("PORT", "5000"))
    )
