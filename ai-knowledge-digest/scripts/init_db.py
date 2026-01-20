from uuid import uuid4
from datetime import datetime

from app.database.db import SessionLocal
from app.database.models import User, Source


def seed():
    db = SessionLocal()

    # -------------------------
    # Create users (if not exists)
    # -------------------------
    users_data = [
        {
            "email": "rj29112911@gmail.com",
            "interests": ["LLMs", "MLOps", "Startups"],
        },
        {
            "email": "priyanshu7103pp@gmail.com",
            "interests": ["LLMs", "AI", "MLOps"],
        },
        {
            "email": "prock6451@gmail.com",
            "interests": ["Startups", "VC", "Product"],
        },
    ]

    for u in users_data:
        exists = db.query(User).filter(User.email == u["email"]).first()
        if exists:
            continue

        db.add(
            User(
                id=uuid4(),
                email=u["email"],
                interests=u["interests"],
                created_at=datetime.utcnow(),
            )
        )

    # -------------------------
    # Create sources
    # -------------------------
    sources_data = [
        ("Ars Technica", "blog", 0.9),
        ("Hacker News", "blog", 0.8),
        ("YouTube", "youtube", 0.7),
        ("Newsletter", "newsletter", 0.7),
    ]

    for name, type_, score in sources_data:
        exists = db.query(Source).filter(Source.name == name).first()
        if not exists:
            db.add(Source(name=name, type=type_, reliability_score=score))

    db.commit()
    db.close()

    print("✅ Database seeded successfully")


if __name__ == "__main__":
    seed()
