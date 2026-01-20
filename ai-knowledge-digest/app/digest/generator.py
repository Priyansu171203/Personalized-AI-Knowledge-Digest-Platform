from datetime import datetime, timedelta
import uuid

from app.database.models import Digest, User, Article
from app.config.logging import logger
from app.ranking.ranker import ArticleRanker


class Generator:
    def __init__(self, db, processor):
        self.db = db
        self.processor = processor
        self.ranker = ArticleRanker()

    def generate_for_all_users(self, db) -> int:
        users = db.query(User).all()
        today = datetime.utcnow().date()

        digest_count = 0

        for user in users:
            # --------------------------------------------------
            # 1️⃣ Idempotency check
            # --------------------------------------------------
            existing = (
                db.query(Digest)
                .filter(
                    Digest.user_id == user.id,
                    Digest.generated_date == today,
                )
                .first()
            )

            if existing:
                logger.info(f"Digest already exists for user {user.id}, skipping")
                continue

            # --------------------------------------------------
            # 2️⃣ Fetch recent articles (last 7 days)
            # --------------------------------------------------
            since = datetime.utcnow() - timedelta(days=7)

            articles = db.query(Article).filter(Article.published_at >= since).all()

            if not articles:
                logger.warning("No recent articles for digest")
                continue

            # --------------------------------------------------
            # 3️⃣ Rank articles for this user ✅ (NEW)
            # --------------------------------------------------
            ranked_articles = self.ranker.rank(articles, user)

            top_articles = ranked_articles[:5]

            article_ids = [a.id for a in top_articles]

            # --------------------------------------------------
            # 4️⃣ AI-generated overview
            # --------------------------------------------------
            overview = self.processor.generate_overview(
                top_articles,
                user.interests,
            )

            # --------------------------------------------------
            # 5️⃣ Persist digest
            # --------------------------------------------------
            digest = Digest(
                id=uuid.uuid4(),
                user_id=user.id,
                generated_date=today,
                overview=overview,
                article_ids=article_ids,
            )

            db.add(digest)
            db.commit()

            logger.info(
                f"Generated digest for user {user.id} with {len(article_ids)} articles"
            )

            digest_count += 1

        return digest_count
