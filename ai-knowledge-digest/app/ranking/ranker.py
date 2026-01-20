from datetime import datetime, timedelta
from typing import List

from app.database.models import Article, User
from app.config.logging import logger


class ArticleRanker:
    """Rank articles for a user"""

    def rank(self, articles: List[Article], user: User) -> List[Article]:
        scored = []

        for article in articles:
            score = 0.0

            # -----------------------------
            # 1️⃣ Interest relevance
            # -----------------------------
            if article.topic and user.interests:
                matches = sum(
                    1
                    for interest in user.interests
                    if interest.lower() in article.topic.lower()
                )
                score += matches * 2.0

            # -----------------------------
            # 2️⃣ Recency (last 7 days)
            # -----------------------------
            if article.published_at:
                days_old = (datetime.utcnow() - article.published_at).days
                if days_old <= 7:
                    score += max(0, 7 - days_old) / 7

            # -----------------------------
            # 3️⃣ Source reliability
            # -----------------------------
            if article.source and article.source.reliability_score:
                score += article.source.reliability_score

            scored.append((score, article))

        # Sort by score DESC
        scored.sort(key=lambda x: x[0], reverse=True)

        logger.info(f"Ranked {len(scored)} articles for user {user.email}")

        return [article for _, article in scored]
