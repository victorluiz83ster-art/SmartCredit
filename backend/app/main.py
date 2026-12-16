from flask import Flask, jsonify
from flask_cors import CORS
from app.core.database import init_db
from app.routes import auth_bp, solicitantes_bp, analise_bp


def create_app() -> Flask:
    app = Flask(__name__)
    CORS(app)

    init_db()

    app.register_blueprint(auth_bp)
    app.register_blueprint(solicitantes_bp)
    app.register_blueprint(analise_bp)

    @app.get("/api/health")
    def health():
        return jsonify(
            {
                "status": "online",
                "banco": "sqlite3",
                "finalidade": "Acadêmica e demonstrativa (apoio à análise com revisão humana e LGPD)",
            }
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)