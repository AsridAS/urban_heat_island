from flask import Flask, jsonify, render_template
from config import Config
from db import query_all
from modules.authentication import auth_bp, role_required
from modules.user_management import users_bp


def create_app():
    Config.check()
    app = Flask(__name__)
    app.config.from_object(Config)

    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)

    @app.route("/")
    def home():
        return render_template("index.html")

    @app.route("/admin")
    @role_required("admin")
    def admin_dashboard():
        return render_template("admin_dashboard.html")

    @app.route("/municipality")
    @role_required("municipality")
    def municipality_dashboard():
        return render_template("municipality_dashboard.html")

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("403.html"), 403

    @app.route("/health")
    def health():
        try:
            levels = query_all(
                "SELECT risk_level, min_temp, max_temp FROM risk_thresholds ORDER BY sort_order"
            )
            cities = query_all("SELECT name, state FROM cities")
            return jsonify(status="ok", database="connected",
                           risk_levels=levels, cities=cities)
        except Exception as e:
            return jsonify(status="error", message=str(e)), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)