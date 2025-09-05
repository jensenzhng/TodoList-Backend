from flask import Flask, jsonify, render_template
import firebase_admin
from firebase_admin import credentials, firestore
from firebase_admin import auth as admin_auth

app = Flask(__name__)

# Initialize Firebase Admin SDK
cred = credentials.Certificate("serviceAccountKey.json")  # download from Firebase
firebase_admin.initialize_app(cred)
db = firestore.client()


@app.route("/leaderboard")
def leaderboard():
    todos = db.collection_group("todos").stream()

    counts = {}
    for todo in todos:
        user_id = todo.reference.parent.parent.id
        counts[user_id] = counts.get(user_id, 0) + 1

    leaderboard_data = []
    for uid, count in counts.items():
        try:
            user_record = admin_auth.get_user(uid)
            email = user_record.email
        except Exception:
            email = None
        leaderboard_data.append({"userId": uid, "email": email, "count": count})

    leaderboard_data = sorted(leaderboard_data, key=lambda x: x["count"], reverse=True)[:5]
    return jsonify(leaderboard_data)


@app.route("/")
def index():
    users_ref = db.collection("users")
    users = users_ref.stream()

    leaderboard_data = []
    for user in users:
        todos_ref = users_ref.document(user.id).collection("todos")
        todos = todos_ref.stream()
        todo_count = sum(1 for _ in todos)
        leaderboard_data.append({"userId": user.id, "count": todo_count})

    leaderboard_data = sorted(leaderboard_data, key=lambda x: x["count"], reverse=True)[:5]

    return render_template("leaderboard.html", leaderboard=leaderboard_data)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
