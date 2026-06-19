import json
import os
from datetime import datetime

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy

from ai_service import audit_with_gemini

load_dotenv()

db = SQLAlchemy()


class DocumentAudit(db.Model):
    __tablename__ = "document_audits"

    id = db.Column(db.Integer, primary_key=True)
    document_type = db.Column(db.String(40), nullable=False)
    standard = db.Column(db.String(160), nullable=True)
    original_text = db.Column(db.Text, nullable=False)
    score = db.Column(db.Integer, nullable=False, default=0)
    risk_level = db.Column(db.String(20), nullable=False, default="Medio")
    result_json = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-change-me")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL",
        "DATABASE_URL=mysql+pymysql://root:12345@localhost/auditoria_ia?charset=utf8mb4",
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "project": "Auditoría Documental IA"})

    @app.post("/api/analyze")
    def analyze():
        data = request.get_json(silent=True) or {}
        text = (data.get("text") or "").strip()
        doc_type = (data.get("document_type") or "general").strip()
        standard = (data.get("standard") or "").strip()

        if len(text) < 30:
            return jsonify({"error": "Escribe al menos 30 caracteres para analizar."}), 400

        result = audit_with_gemini(text=text, doc_type=doc_type, standard=standard)
        score = int(result.get("score", 0))
        risk_level = str(result.get("risk_level", "Medio"))

        audit = DocumentAudit(
            document_type=doc_type,
            standard=standard,
            original_text=text,
            score=score,
            risk_level=risk_level,
            result_json=json.dumps(result, ensure_ascii=False),
        )
        db.session.add(audit)
        db.session.commit()

        result["audit_id"] = audit.id
        result["created_at"] = audit.created_at.isoformat()
        return jsonify(result)

    @app.get("/api/history")
    def history():
        audits = DocumentAudit.query.order_by(DocumentAudit.created_at.desc()).limit(10).all()
        return jsonify([
            {
                "id": item.id,
                "document_type": item.document_type,
                "standard": item.standard,
                "score": item.score,
                "risk_level": item.risk_level,
                "created_at": item.created_at.isoformat(),
            }
            for item in audits
        ])

    @app.cli.command("init-db")
    def init_db_command():
        """Crea las tablas dentro de la base de datos configurada."""
        db.create_all()
        print("Base de datos inicializada correctamente.")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
