from deepface import DeepFace
import numpy as np
import json
from sqlalchemy import select
from database.db import SessionLocal
from database.models import Member, MemberEmbedding

def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    denom = (np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0:
        return -1.0
    return float(np.dot(a,b) / denom)

def compute_embedding(img, detector_backend="retinaface") -> np.ndarray:
    rep = DeepFace.represent(img_path=img, detector_backend=detector_backend, model_name="Facenet")
    emb = np.array(rep[0]["embedding"], dtype=np.float32)
    return emb

def load_known_embeddings(session=None):
    own_session = False
    if session is None:
        session = SessionLocal()
        own_session = True
    q = session.execute(select(MemberEmbedding.id, MemberEmbedding.member_id, MemberEmbedding.embedding))
    items = []
    for emb_id, member_id, emb_json in q:
        vec = np.array(json.loads(emb_json), dtype=np.float32)
        items.append((emb_id, member_id, vec))
    if own_session:
        session.close()
    return items

def best_match(embedding: np.ndarray, known, threshold: float = 0.60):
    best_member = None
    best_score = -1.0
    for _, member_id, vec in known:
        s = cosine_similarity(embedding, vec)
        if s > best_score:
            best_score = s
            best_member = member_id
    if best_score >= threshold:
        return best_member, best_score
    return None, best_score

def enroll_embedding(member_id: int, img):
    emb = compute_embedding(img)
    emb_json = json.dumps(emb.tolist())
    session = SessionLocal()
    me = MemberEmbedding(member_id=member_id, embedding=emb_json)
    session.add(me)
    session.commit()
    session.close()
    return True
