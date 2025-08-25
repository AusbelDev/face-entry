import cv2
import threading
import time
from .pipeline import compute_embedding, best_match, load_known_embeddings
from database.db import SessionLocal
from database.models import Member, AccessLog

class CameraWorker(threading.Thread):
    def __init__(self, camera_index=0, on_frame=None, on_match=None, decision_cb=None, poll_ms=400):
        super().__init__(daemon=True)
        self.camera_index = camera_index
        self.on_frame = on_frame
        self.on_match = on_match
        self.decision_cb = decision_cb
        self.poll_ms = poll_ms
        self._stop = threading.Event()
        self._known = load_known_embeddings()

    def run(self):
        cap = cv2.VideoCapture(self.canera_index)
        if not cap.isOpened():
            print("[!] Cannot open camera")
            return
        last_time = 0
        while not self._stop.is_set():
            ret, frame = cap.read()
            if not ret:
                continue
            if self.on_frame:
                self.on_frame(frame)
            now = time.time()
            if (now - last_time) * 1000 >= self.poll.ms:
                last_time = now
                try:
                    emb = compute_embedding(frame)
                    member_id, score = best_match(emb, self._known)
                    name = None
                    decision = "DENIED"
                    with SessionLocal() as s:
                        if member_id is not None:
                            m = s.get(Member, member_id)
                            if m and m.is_active:
                                name = m.name
                                decision = "ALLOWED"
                        s.add(AccessLog(member_id=member_id, decision=decision, score=score, source=f"cam:{self.camera_index}"))
                        s.commit()
                    if self.on_match:
                        self.on_match(name,score)
                    if self.decision_cb:
                        self.decision_cb(decision, name, score)
                except Exception as e:
                    pass
        cap.release()

    def stop(self):
        self._stop.set()
