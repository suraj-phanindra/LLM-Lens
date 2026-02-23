"""Sentiment classification for brand mentions."""

import json
import re
from llmlens.core.logger import logger
from llmlens.llm.registry import get_llm_client


class SentimentClassifier:
    """Classifies sentiment of brand mentions using LLM-as-analyst."""

    SENTIMENT_PROMPT = """Rate the sentiment toward "{brand_name}" in this text.

Return ONLY valid JSON:
{{"sentiment": "positive|neutral|negative|mixed", "score": <float from -1.0 to 1.0>, "reasoning": "<brief explanation>"}}

Text:
{text}"""

    async def classify(self, brand_name: str, text: str) -> dict:
        """Classify sentiment toward a specific brand in text."""
        try:
            client = get_llm_client("anthropic")
            model = client.budget_model()
            prompt = self.SENTIMENT_PROMPT.format(brand_name=brand_name, text=text[:2000])
            result = await client.query(prompt, model=model, max_tokens=256)

            json_match = re.search(r'\{.*\}', result.text, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                return {
                    "sentiment": data.get("sentiment", "neutral"),
                    "score": float(data.get("score", 0.0)),
                }
        except Exception as e:
            await logger.awarning("Sentiment classification failed", error=str(e))

        return {"sentiment": "neutral", "score": 0.0}

    async def classify_batch(self, mentions: list[dict], text: str) -> list[dict]:
        """Classify sentiment for multiple brand mentions."""
        for mention in mentions:
            if not mention.get("sentiment"):
                result = await self.classify(mention["brand_name"], text)
                mention["sentiment"] = result["sentiment"]
                mention["sentiment_score"] = result["score"]
        return mentions
