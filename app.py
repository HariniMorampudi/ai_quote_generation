from flask import Flask, render_template, request, session, redirect, url_for
import requests
import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

# DATABASE CONNECTION
con = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_DATABASE")
)
cursor = con.cursor()

# API CONFIG
APIKEY = os.getenv("APIKEY")
url = "https://api.api-ninjas.com/v1/quotes"
headers = {"X-Api-Key": APIKEY}

def get_quote():
    response = requests.get(url, headers=headers)
    data = response.json()
    if isinstance(data, list) and data:
        return data[0]["quote"], data[0]["author"], data[0]["category"]
    return "No quote", "Unknown", "None"

# ---------- ROUTES ----------

@app.route("/")
def home():
    # if user not logged in, redirect to login
    if "user_id" not in session:
        return redirect(url_for("login"))

    quote, author, category = get_quote()
    return render_template("ai_quote.html", quote1=quote, author1=author, category1=category)


@app.route("/reg", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (name, email, password)
        )
        con.commit()
        return redirect(url_for("login"))

    return render_template("reg.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        cursor.execute(
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email, password)
        )
        user = cursor.fetchone()

        if user:
            session["user_id"] = user[0]
            session["user_name"] = user[1]
            return redirect(url_for("home"))   # ← quote page
        else:
            return "Invalid email or password"

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
