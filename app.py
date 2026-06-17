from flask import Flask, request, redirect, session

import sqlite3
import bcrypt

app = Flask(__name__)
app.secret_key = "secretkey"

# Create Database
conn = sqlite3.connect("users.db")
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS users(
id INTEGER PRIMARY KEY,
username TEXT,
password BLOB
)
""")

conn.commit()
conn.close()


@app.route("/")
def home():
    return '''
    <h2>Secure Login System</h2>
    <a href="/register">Register</a><br><br>
    <a href="/login">Login</a>
    '''


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        hashed = bcrypt.hashpw(
            password.encode(),
            bcrypt.gensalt()
        )

        conn = sqlite3.connect("users.db")
        c = conn.cursor()

        c.execute(
            "INSERT INTO users(username,password) VALUES(?,?)",
            (username, hashed)
        )

        conn.commit()
        conn.close()

        return "Registered Successfully! <a href='/login'>Login</a>"

    return '''
    <h2>Register</h2>
    <form method="post">
    Username:<br>
    <input name="username"><br><br>

    Password:<br>
    <input type="password" name="password"><br><br>

    <input type="submit" value="Register">
    </form>
    '''


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        c = conn.cursor()

        c.execute(
            "SELECT password FROM users WHERE username=?",
            (username,)
        )

        user = c.fetchone()

        conn.close()

        if user and bcrypt.checkpw(
            password.encode(),
            user[0]
        ):
            session["user"] = username
            return redirect("/dashboard")

        return "Invalid Login"

    return '''
    <h2>Login</h2>
    <form method="post">
    Username:<br>
    <input name="username"><br><br>

    Password:<br>
    <input type="password" name="password"><br><br>

    <input type="submit" value="Login">
    </form>
    '''


@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    return f'''
    <h2>Welcome {session["user"]}</h2>
    <a href="/logout">Logout</a>
    '''


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")


app.run(debug=True)