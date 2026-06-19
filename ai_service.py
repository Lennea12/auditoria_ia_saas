import json
import os
import re
from typing import Any, Dict, List


def _find_json(text: str) -> Dict[str, Any]:
    """Intenta extraer JSON incluso si el modelo devuelve texto alrededor."""
    if not text:
        raise ValueError("Respuesta vacía de IA")

    cleaned = text.strip()
    cleaned = re.sub(r"^```json\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"^```\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(cleaned[start : end + 1])
        raise


def _risk_level(score: int) -> str:
    if score >= 85:
        return "Bajo"
    if score >= 65:
        return "Medio"
    return "Alto"


def demo_audit(text: str, doc_type: str, standard: str) -> Dict[str, Any]:
    """Análisis local para que el proyecto funcione sin API Key."""
    words = re.findall(r"\w+", text.lower(), flags=re.UNICODE)
    word_count = len(words)
    sentences = max(1, len(re.findall(r"[.!?¿¡]+", text)))
    avg_sentence = round(word_count / sentences, 1)

    warnings: List[Dict[str, str]] = []
    repeated = []
    for word in sorted(set(words)):
        if len(word) > 4 and words.count(word) >= 5:
            repeated.append(word)
    if repeated:
        warnings.append({
            "title": "Repetición de términos",
            "severity": "Media",
            "detail": f"Se repiten demasiado estas palabras: {', '.join(repeated[:6])}."
        })

    if avg_sentence > 28:
        warnings.append({
            "title": "Oraciones largas",
            "severity": "Media",
            "detail": "El promedio de palabras por oración es alto. Conviene dividir ideas largas."
        })

    risk_keywords = ["penalización", "incumplimiento", "rescisión", "confidencialidad", "demanda", "plagio", "sanción", "multa"]
    detected = [k for k in risk_keywords if k in text.lower()]
    if detected:
        warnings.append({
            "title": "Posibles términos de riesgo",
            "severity": "Alta",
            "detail": f"Se encontraron palabras sensibles: {', '.join(detected)}. Revisa el contexto legal o académico."
        })

    missing = []
    if doc_type == "legal" and "firma" not in text.lower():
        missing.append("firma o aceptación de las partes")
    if doc_type == "tesis" and "referencia" not in text.lower() and "bibliografía" not in text.lower():
        missing.append("referencias o bibliografía")
    if doc_type == "prensa" and "fecha" not in text.lower():
        missing.append("fecha del comunicado")
    if missing:
        warnings.append({
            "title": "Elementos posiblemente faltantes",
            "severity": "Media",
            "detail": f"Podrían faltar: {', '.join(missing)}."
        })

    score = 92
    score -= min(35, len(warnings) * 10)
    if word_count < 80:
        score -= 8
    if word_count > 1000:
        score -= 4
    score = max(35, min(98, score))

    return {
        "score": score,
        "risk_level": _risk_level(score),
        "summary": f"Auditoría demo para documento tipo '{doc_type}'. Se analizaron {word_count} palabras bajo el criterio: {standard or 'general'}.",
        "metrics": {
            "clarity": max(45, min(98, score + 4)),
            "compliance": max(40, min(96, score - 3)),
            "legal_risk": max(10, min(95, 100 - score + (15 if detected else 0))),
            "style": max(45, min(97, score + 1)),
        },
        "findings": warnings or [
            {
                "title": "Sin alertas críticas en modo demo",
                "severity": "Baja",
                "detail": "El texto parece claro. Para una auditoría profesional, activa la API de Gemini."
            }
        ],
        "recommendations": [
            "Agrega encabezado, fecha, responsable y versión del documento.",
            "Usa párrafos cortos y separa obligaciones, riesgos y conclusiones.",
            "Pide revisión humana antes de publicar o firmar documentos importantes."
        ],
        "mode": "demo"
    }


def audit_with_gemini(text: str, doc_type: str, standard: str) -> Dict[str, Any]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash").strip()

    if not api_key:
        return demo_audit(text, doc_type, standard)

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        prompt = f"""
Eres una IA experta en auditoría documental, legal, académica y de comunicación.
Analiza el texto y responde SOLO en JSON válido, sin markdown.

Tipo de documento: {doc_type}
Norma o criterio de revisión: {standard or 'general'}

Texto:
{text}

Devuelve exactamente esta estructura:
{{
  "score": número entero de 0 a 100,
  "risk_level": "Bajo" | "Medio" | "Alto",
  "summary": "resumen breve del análisis",
  "metrics": {{
    "clarity": número de 0 a 100,
    "compliance": número de 0 a 100,
    "legal_risk": número de 0 a 100,
    "style": número de 0 a 100
  }},
  "findings": [
    {{"title": "hallazgo", "severity": "Baja|Media|Alta", "detail": "explicación"}}
  ],
  "recommendations": ["recomendación concreta 1", "recomendación concreta 2", "recomendación concreta 3"],
  "mode": "gemini"
}}
""".strip()

        response = client.models.generate_content(model=model, contents=prompt)
        result = _find_json(response.text)
        result["mode"] = "gemini"
        return result
    except Exception as exc:
        fallback = demo_audit(text, doc_type, standard)
        fallback["summary"] = "No se pudo usar la IA real; se activó el análisis demo. Error: " + str(exc)[:180]
        fallback["mode"] = "demo-fallback"
        return fallback
