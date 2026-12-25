from flask import Flask, request, redirect, render_template_string
from pymongo import MongoClient
from bson.objectid import ObjectId

app = Flask(__name__)

# PASTE YOUR ATLAS STRING HERE
client = MongoClient("mongodb+srv://alexmugaviri72_db_user:qjGd8MvPFT6BwnWV@cluster1.gy61qed.mongodb.net/?retryWrites=true&w=majority")
db = client["would_you_rather"]
questions = db["questions"]

# Seed questions if empty
if questions.count_documents({}) == 0:
    questions.insert_many([
        {"option_a": "Have R1 million", "option_b": "Be famous", "votes_a": 0, "votes_b": 0},
        {"option_a": "Never use WhatsApp again", "option_b": "Never eat takeaway again", "votes_a": 0, "votes_b": 0},
        {"option_a": "Be funny", "option_b": "Be rich", "votes_a": 0, "votes_b": 0},
        {"option_a": "Live in Cape Town forever", "option_b": "Travel the world but never come back", "votes_a": 0, "votes_b": 0},
        {"option_a": "Date a broke funny person", "option_b": "Date a rich boring person", "votes_a": 0, "votes_b": 0},
    ])

HTML = """
<h1 style="text-align:center;font-family:Arial">🤔 WOULD YOU RATHER</h1>
<div style="max-width:500px;margin:auto;font-family:Arial">
{% for q in questions %}
<div style="border:1px solid #ddd;padding:15px;border-radius:10px;margin-bottom:15px">
  <h3>Would you rather...</h3>
  <p><b>A:</b> {{ q.option_a }} - {{ q.votes_a }} votes ({{ q.pct_a }}%)</p>
  <div style="background:#eee;height:10px;border-radius:5px"><div style="background:green;height:10px;width:{{ q.pct_a }}%;border-radius:5px"></div></div>
  <p><b>B:</b> {{ q.option_b }} - {{ q.votes_b }} votes ({{ q.pct_b }}%)</p>
  <form action="/vote/{{ q._id }}" method="POST" style="display:flex;gap:10px;margin-top:10px">
    <button name="choice" value="a" style="flex:1;padding:10px;background:#4CAF50;color:white;border:none;border-radius:8px">Vote A</button>
    <button name="choice" value="b" style="flex:1;padding:10px;background:#2196F3;color:white;border:none;border-radius:8px">Vote B</button>
  </form>
</div>
{% endfor %}

<h3>Add your own question</h3>
<form action="/add" method="POST">
  <input name="a" placeholder="Option A" required style="width:100%;padding:10px;margin-bottom:5px">
  <input name="b" placeholder="Option B" required style="width:100%;padding:10px;margin-bottom:5px">
  <button style="width:100%;padding:10px;background:black;color:white;border:none;border-radius:8px">ADD QUESTION</button>
</form>
</div>
"""

@app.route("/")
def home():
    all_q = list(questions.find())
    for q in all_q:
        total = q["votes_a"] + q["votes_b"]
        q["pct_a"] = int(q["votes_a"] / total * 100) if total else 50
        q["pct_b"] = 100 - q["pct_a"] if total else 50
    return render_template_string(HTML, questions=all_q)

@app.route("/vote/<id>", methods=["POST"])
def vote(id):
    choice = request.form.get("choice")
    if choice == "a":
        questions.update_one({"_id": ObjectId(id)}, {"$inc": {"votes_a": 1}})
    else:
        questions.update_one({"_id": ObjectId(id)}, {"$inc": {"votes_b": 1}})
    return redirect("/")

@app.route("/add", methods=["POST"])
def add():
    questions.insert_one({
        "option_a": request.form.get("a"),
        "option_b": request.form.get("b"),
        "votes_a": 0, "votes_b": 0
    })
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)