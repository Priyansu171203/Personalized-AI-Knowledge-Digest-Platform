from app.ai.openrouter_client import OpenRouterClient
from app.config.logging import logger
import json
import re


class Processor:
    def __init__(self):
        self.client = OpenRouterClient()

    # -----------------------------------
    # Article-level summarization
    # -----------------------------------
    def process_article(self, content: str) -> dict:
        system_prompt = (
            "You are an expert technology analyst. "
            "Summarize the content clearly for a busy professional."
        )

        user_prompt = f"""
CONTENT:
{content}

TASK:
Return STRICT JSON with:
- summary: 3–4 sentence summary
- takeaways: list of 3 bullet points
- topic: single word topic
"""

        try:
            response = self.client.chat(system_prompt, user_prompt)
            return self._safe_parse(response)

        except Exception as e:
            logger.error(f"AI processing failed: {e}")
            return {
                "summary": "",
                "takeaways": [],
                "topic": "General",
            }

    # -----------------------------------
    # Digest overview
    # -----------------------------------
    def generate_overview(self, articles, interests) -> str:
        titles = "\n".join(f"- {a.title}" for a in articles)

        prompt = f"""
User interests: {", ".join(interests)}

Articles:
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

    # -----------------------------------
    # SAFE JSON PARSER (CRITICAL)
    # -----------------------------------
    def _safe_parse(self, text: str) -> dict:
        if not text:
            return {"summary": "", "takeaways": [], "topic": "General"}

        # Remove ```json fences if present
        cleaned = re.sub(r"```json|```", "", text).strip()

        try:
            data = json.loads(cleaned)
            return {
                "summary": data.get("summary", ""),
                "takeaways": data.get("takeaways", []),
                "topic": data.get("topic", "General"),
            }

        except Exception:
            # Fallback: treat whole text as summary
            return {
                "summary": cleaned,
                "takeaways": [],
                "topic": "General",
            }
