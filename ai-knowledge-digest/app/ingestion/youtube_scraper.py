from youtube_transcript_api import YouTubeTranscriptApi
from app.config.logging import logger
import requests


class YouTubeScraper:
    """
    Scrapes recent YouTube videos by channel ID.
    Pulls transcripts when available.
    """

    CHANNELS = [
        {
            "name": "Two Minute Papers",
            "channel_id": "UCbfYPyITQ-7l4upoX8nvctg",
            "topic_hint": "ai",
        },
        {
            "name": "Fireship",
            "channel_id": "UCsBjURrPoezykLs9EqgamOA",
            "topic_hint": "dev",
        },
        {
            "name": "Y Combinator",
            "channel_id": "UCcefcZRL2oaA_uBNeo5UOWg",
            "topic_hint": "startup",
        },
    ]

    MAX_VIDEOS = 3

    def scrape(self):
        articles = []

        for channel in self.CHANNELS:
            try:
                feed_url = (
                    f"https://www.youtube.com/feeds/videos.xml"
                    f"?channel_id={channel['channel_id']}"
                )

                import feedparser

                feed = feedparser.parse(feed_url)

                for entry in feed.entries[: self.MAX_VIDEOS]:
                    video_id = entry.yt_videoid

                    try:
                        transcript = YouTubeTranscriptApi.get_transcript(video_id)
                        text = " ".join(chunk["text"] for chunk in transcript)

                    except Exception:
                        text = entry.get("summary", "")

                    articles.append(
                        {
                            "title": entry.title,
                            "url": entry.link,
                            "content": text,
                            "published_at": None,
                            "source": channel["name"],
                            "topic_hint": channel["topic_hint"],
                        }
                    )

            except Exception as e:
                logger.warning(f"YouTube channel error ({channel['name']}): {e}")

        logger.info(f"Scraped {len(articles)} articles from YouTube")
        return articles
