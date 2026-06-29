import os
import firebase_admin
from firebase_admin import credentials, firestore

# Path to the service account key (adjust if stored elsewhere)
key_path = os.path.join(os.path.dirname(__file__), "secrets", "serviceAccountKey.json")
if not os.path.isfile(key_path):
    raise FileNotFoundError(f"Firebase service account key not found at {key_path}")

cred = credentials.Certificate(key_path)
# Initialize app only if not already initialized
if not firebase_admin._apps:
    firebase_admin.initialize_app(cred)

db = firestore.client()
# Write a test document
col_ref = db.collection("test")
doc_ref = col_ref.document("ping")
doc_ref.set({"msg": "hello from VS Code"})
print("Document written:", doc_ref.get().to_dict())
