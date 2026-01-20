from youtube_transcript_api import YouTubeTranscriptApi
from app.config.logging import logger


class YouTubeScraper:
    VIDEO_IDS = ["dQw4w9WgXcQ"]

    def scrape(self):
        api = YouTubeTranscriptApi()
        articles = []

        for vid in self.VIDEO_IDS:
            try:
                transcript = api.fetch(video_id=vid)
                text = " ".join(chunk.text for chunk in transcript)

                articles.append(
                    {
                        "title": f"YouTube Video {vid}",
                        "url": f"https://www.youtube.com/watch?v={vid}",
                        "content": text,
                        "published_at": None,
                    }
                )

            except Exception as e:
                logger.warning(f"YouTube error {vid}: {e}")

        return articles
