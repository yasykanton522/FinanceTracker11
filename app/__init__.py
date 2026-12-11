
from flask import Flask, render_template


def create_app():
    app = Flask(__name__)

    @app.route("/")
    @app.route("/login")
    def login():
        return render_template("login.html")

    @app.route("/register")
    def register():
        return render_template("register.html")

    @app.route("/changed-password")
    def changed_password():
        return render_template("change_password.html")

    @app.route("/dashboard")
    def dashboard():
        return render_template("dashboard.html")

    @app.route("/transactions")
    def transactions():
        return render_template("transactions.html")

    @app.route("/budgets")
    def budgets():
        return render_template("budgets.html")

    @app.route("/analytics")
    def analytics():
        return render_template("analytics.html")

    @app.route("/settings")
    def settings():
        return render_template("settings.html")

    return app
