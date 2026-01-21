from app.ai.openrouter_client import OpenRouterClient
from app.config.logging import logger
import json
import re


class Processor:
    """
    Responsible ONLY for AI work.
    - Per-article summarization
    - Digest overview generation
    """

    def __init__(self):
        self.client = OpenRouterClient()

    # --------------------------------------------------
    # ARTICLE LEVEL SUMMARIZATION (RUN ONCE PER ARTICLE)
    # --------------------------------------------------
    def summarize_article(self, raw_text: str) -> dict:
        system_prompt = (
            "You are a senior technology newsletter editor. "
            "You write extremely concise summaries for email digests."
        )

        user_prompt = f"""
ARTICLE CONTENT:
{raw_text}

TASK:
Return STRICT JSON with:
- summary: ONE or TWO sentences, max 40 words total
- takeaways: list of EXACTLY 3 very short bullet points (5–7 words each)
- topic: ONE lowercase word (ai, llm, mlops, startup, cloud, security, devtools)
"""

        try:
            response = self.client.chat(system_prompt, user_prompt)
            return self._safe_parse(response)

        except Exception as e:
            logger.error(f"Article summarization failed: {e}")
            return {
                "summary": "",
                "takeaways": [],
                "topic": "general",
            }

        # --------------------------------------------------

    # BACKWARD COMPATIBILITY (CRITICAL)
    # --------------------------------------------------
    def process_article(self, raw_text: str) -> dict:
        """
        Compatibility wrapper.
        Generator calls this method.
        """
        return self.summarize_article(raw_text)

    # --------------------------------------------------
    # DIGEST OVERVIEW (PER USER)
    # --------------------------------------------------
    def generate_overview(self, articles, interests) -> str:
        titles = "\n".join(f"- {a.title}" for a in articles)

        prompt = f"""
User interests: {", ".join(interests)}

Articles selected:
{titles}

Write a short professional daily digest overview (3–4 lines).
"""

        try:
            return self.client.chat(
                "You are a professional tech newsletter editor.",
                prompt,
            )
        except Exception as e:
            logger.error(f"Overview generation failed: {e}")
            return ""

    # --------------------------------------------------
    # SAFE JSON PARSER (NO LEAKS)
    # --------------------------------------------------
    def _safe_parse(self, text: str) -> dict:
        if not text:
            return {"summary": "", "takeaways": [], "topic": "general"}

        cleaned = re.sub(r"```json|```", "", text).strip()

        try:
            data = json.loads(cleaned)
            return {
                "summary": data.get("summary", "").strip(),
                "takeaways": data.get("takeaways", []),
                "topic": data.get("topic", "general").lower(),
            }

        except Exception:
            return {
                "summary": cleaned,
                "takeaways": [],
                "topic": "general",
            }
