from database.db import SessionLocal
from database.models import Member
from .pipeline import enroll_embedding

def create_member_and_enroll(name: str, email: str | None, phone: str | None, img):
    s = SessionLocal()
    m = Member(name=name, email=email, phone=phone)
    print(m.id)
    s.add(m)
    enroll_embedding(m.id, img)
    s.close()
    return m.id
