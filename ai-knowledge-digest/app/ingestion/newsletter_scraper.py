import feedparser
from app.config.logging import logger


class NewsletterScraper:
    """
    Scrapes RSS-based newsletters.
    Each item is converted into a raw article.
    AI summarization happens later.
    """

    FEEDS = [
        {
            "name": "The Pragmatic Engineer",
            "url": "https://newsletter.pragmaticengineer.com/feed",
            "topic_hint": "product",
        },
        {
            "name": "The Batch (Andrew Ng)",
            "url": "https://www.deeplearning.ai/the-batch/feed/",
            "topic_hint": "ai",
        },
        {
            "name": "TLDR AI",
            "url": "https://tldr.tech/ai/rss",
            "topic_hint": "ai",
        },
        {
            "name": "Stratechery",
            "url": "https://stratechery.com/feed/",
            "topic_hint": "business",
        },
    ]

    def scrape(self):
        articles = []

        for feed in self.FEEDS:
            try:
                parsed = feedparser.parse(feed["url"])

                for entry in parsed.entries[:5]:
                    content = ""

                    if hasattr(entry, "content") and entry.content:
                        content = entry.content[0].value
                    else:
                        content = entry.get("summary", "")

                    articles.append(
                        {
                            "title": entry.title,
                            "url": entry.link,
                            "content": content,
                            "published_at": None,
                            "source": feed["name"],
                            "topic_hint": feed["topic_hint"],
                        }
                    )

            except Exception as e:
                logger.warning(f"Newsletter error ({feed['name']}): {e}")

        logger.info(f"Scraped {len(articles)} articles from newsletters")
        return articles
