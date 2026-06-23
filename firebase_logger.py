import os
import firebase_admin
from firebase_admin import credentials, firestore
import yaml

# Load configuration
config_path = os.path.join(os.path.dirname(__file__), "config.yaml")
with open(config_path, "r", encoding="utf-8") as f:
    cfg = yaml.safe_load(f)

cred_path = cfg["firebase"]["credentials_path"]
if not firebase_admin._apps:
    cred = credentials.Certificate(cred_path)
    firebase_admin.initialize_app(cred)

# Firestore client
db = firestore.client()

def log_query(dni: str, session_token: str, timestamp: str, question: str, answer: str, sources: list):
    """Guarda un registro de consulta en la colección `queries`.
    Parameters
    ----------
    dni : str
        Número de DNI del usuario.
    session_token : str
        Token de sesión para auditoría.
    timestamp : str
        ISO‑8601 timestamp.
    question : str
        Texto de la pregunta del usuario.
    answer : str
        Respuesta generada por Gemma.
    sources : list
        Lista de dicts con ``title`` y ``url`` de los documentos fuente.
    """
    doc = {
        "dni": dni,
        "session_token": session_token,
        "timestamp": timestamp,
        "question": question,
        "answer": answer,
        "sources": sources,
    }
    db.collection("queries").add(doc)

def save_document_metadata(doc_id: str, metadata: dict):
    """Guarda o actualiza los metadatos de un documento PDF.
    ``doc_id`` suele ser el nombre del archivo sin extensión.
    """
    db.collection("documents").document(doc_id).set(metadata, merge=True)

def get_latest_embeddings_meta():
    """Recupera el documento más reciente de ``embeddings_meta`` que contiene la URL del índice.
    Devuelve ``None`` si no hay nada.
    """
    docs = db.collection("embeddings_meta").order_by("timestamp", direction=firestore.Query.DESCENDING).limit(1).stream()
    for d in docs:
        return d.to_dict()
    return None
