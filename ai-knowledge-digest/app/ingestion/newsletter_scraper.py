import feedparser
from app.config.logging import logger


class NewsletterScraper:
    FEEDS = [
        "https://newsletter.pragmaticengineer.com/feed",
    ]

    def scrape(self):
        articles = []

        for feed_url in self.FEEDS:
            feed = feedparser.parse(feed_url)

            for entry in feed.entries[:5]:
                articles.append(
                    {
                        "title": entry.title,
                        "url": entry.link,
                        "content": entry.summary,
                        "published_at": None,
                    }
                )

        logger.info(f"Scraped {len(articles)} articles from newsletter")
        return articles
