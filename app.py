"""
app.py - the Flask web server. It connects browser <-> assessment <-> database.
Run with:  python app.py   then open http://127.0.0.1:5000
"""
import os
from flask import Flask, render_template, request, jsonify
from assessment import assess, ValidationError
import database

app = Flask(__name__)
database.init_db()

@app.route("/")
def home():
    return render_template("index.html", page="assess")

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html", page="dashboard")

@app.route("/assess", methods=["POST"])
def do_assess():
    data = request.get_json(silent=True)      # silent: bad JSON gives None, not a crash
    try:
        result = assess(data)
    except ValidationError as err:
        return jsonify({"error": str(err)}), 400   # 400 = "your request was wrong"
    database.save(data, result)
    return jsonify(result)

@app.route("/summary")
def get_summary():
    return jsonify(database.summary())

if __name__ == "__main__":
    # Debug mode shows errors in the browser: fine on your laptop, never on a
    # real server. Set SAHAY_DEBUG=0 to turn it off.
    app.run(debug=os.environ.get("SAHAY_DEBUG", "1") == "1")
