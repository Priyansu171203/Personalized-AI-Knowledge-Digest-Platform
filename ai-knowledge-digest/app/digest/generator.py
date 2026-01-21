from datetime import datetime, timedelta
import uuid

from app.database.models import Digest, User, Article
from app.config.logging import logger
from app.ranking.ranker import ArticleRanker


# --------------------------------------------------
# STEP 4A — CANONICAL TOPIC MAP (SINGLE SOURCE OF TRUTH)
# --------------------------------------------------
CANONICAL_TOPICS = {
    "ai": ["ai", "artificial intelligence"],
    "llms": ["llm", "llms", "large language model"],
    "mlops": ["mlops", "machine learning ops"],
    "devops": ["devops", "ci/cd"],
    "cloud": ["cloud", "aws", "azure", "gcp"],
    "startup": ["startup", "startups", "founder"],
    "product": ["product", "pm", "product management", "ux"],
    "vc": ["vc", "venture capital", "funding"],
}


def normalize_topic(raw_topic: str) -> str:
    raw = raw_topic.lower()

    if raw in ["llm", "ai", "artificial intelligence", "chatgpt"]:
        return "llms"

    if raw in ["mlops", "devops", "cloud", "infrastructure"]:
        return "mlops"

    if raw in ["startup", "business", "founder", "saas"]:
        return "startups"

    if raw in ["vc", "investment", "funding"]:
        return "vc"

    if raw in ["product", "pm", "ux", "design"]:
        return "product"

    return "general"


def expand_interests(interests: list[str]) -> set[str]:
    """
    Expand user interests into canonical topic set.
    """
    expanded = set()
    for interest in interests:
        key = interest.lower()
        expanded.add(key)
        expanded.update(CANONICAL_TOPICS.get(key, []))
    return expanded


class Generator:
    def __init__(self, db, processor):
        self.db = db
        self.processor = processor
        self.ranker = ArticleRanker()

    # --------------------------------------------------
    # EMAIL SAFE FORMAT
    # --------------------------------------------------
    def _prepare_email_articles(self, articles):
        def short(text: str, max_words: int = 35) -> str:
            words = text.split()
            if len(words) <= max_words:
                return text
            return " ".join(words[:max_words]) + "…"

        return [
            {
                "title": a.title,
                "summary": short(a.summary or ""),
                "url": a.url,
                "topic": a.topic,
            }
            for a in articles
        ]

    # --------------------------------------------------
    # MAIN PIPELINE
    # --------------------------------------------------
    def generate_for_all_users(self, db) -> int:
        users = db.query(User).all()
        today = datetime.utcnow().date()
        since = datetime.utcnow() - timedelta(days=7)

        digest_count = 0

        for user in users:
            # --------------------------------------------------
            # 1️⃣ IDEMPOTENCY
            # --------------------------------------------------
            if (
                db.query(Digest)
                .filter(
                    Digest.user_id == user.id,
                    Digest.generated_date == today,
                )
                .first()
            ):
                logger.info(f"Digest exists for {user.email}, skipping")
                continue

            # --------------------------------------------------
            # 2️⃣ USER INTERESTS → CANONICAL TOPICS
            # --------------------------------------------------
            allowed_topics = expand_interests(user.interests)

            # --------------------------------------------------
            # 3️⃣ FETCH RECENT ARTICLES WITH TOPICS
            # --------------------------------------------------
            all_articles = db.query(Article).filter(Article.published_at >= since).all()

            # --------------------------------------------------
            # 4️⃣ AI SUMMARIZE + NORMALIZE TOPIC (RUN ONCE)
            # --------------------------------------------------
            for article in all_articles:
                if article.summary and article.topic:
                    continue

                ai = self.processor.summarize_article(article.content_md or "")
                article.summary = ai["summary"]
                article.takeaways = ai["takeaways"]
                article.topic = normalize_topic(ai["topic"])
                db.add(article)

            db.commit()

            # --------------------------------------------------
            # 5️⃣ STRICT INTEREST FILTER (CANONICAL TOPIC MATCH)
            # --------------------------------------------------
            filtered_articles = [a for a in all_articles if a.topic in allowed_topics]

            if not filtered_articles:
                logger.warning(
                    f"No articles matched interests for {user.email}: {user.interests}"
                )
                continue  # 🔒 HARD STOP

            # --------------------------------------------------
            # 6️⃣ RANK (ONLY INTEREST-MATCHED ARTICLES)
            # --------------------------------------------------
            ranked = self.ranker.rank(filtered_articles, user)
            top_articles = ranked[:5]

            # --------------------------------------------------
            # 7️⃣ DIGEST OVERVIEW
            # --------------------------------------------------
            overview = self.processor.generate_overview(
                top_articles,
                user.interests,
            )

            # --------------------------------------------------
            # 8️⃣ SAVE DIGEST
            # --------------------------------------------------
            digest = Digest(
                id=uuid.uuid4(),
                user_id=user.id,
                generated_date=today,
                overview=overview,
                article_ids=[a.id for a in top_articles],
            )

            db.add(digest)
            db.commit()

            logger.info(
                f"Generated digest for {user.email} with {len(top_articles)} articles"
            )

            digest_count += 1

        return digest_count
