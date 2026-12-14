from flask import Flask, jsonify, request

app = Flask(__name__)
votes = {"cats": 0, "dogs": 0}

PAGE = """<h1>Cats vs Dogs</h1>
<form method="post" action="/vote"><button name="choice" value="cats">Vote Cats</button>
<button name="choice" value="dogs">Vote Dogs</button></form>
<p>Cats: {cats} | Dogs: {dogs}</p>
<small>v2 - deployed via CI/CD</small>"""


@app.route("/")
def index():
    return PAGE.format(**votes)


@app.route("/vote", methods=["POST"])
def vote():
    choice = request.form.get("choice") or (request.get_json(silent=True) or {}).get("choice")
    if choice not in votes:
        return jsonify(error="choice must be cats or dogs"), 400
    votes[choice] += 1
    return jsonify(votes)


@app.route("/healthz")
def healthz():
    return jsonify(status="ok")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80)
