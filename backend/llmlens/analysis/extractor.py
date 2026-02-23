"""Two-pass brand mention extraction: keyword match + LLM-based NER."""

import json
import re
from llmlens.core.logger import logger
from llmlens.llm.registry import get_llm_client


class BrandExtractor:
    """Extracts brand mentions from LLM response text."""

    EXTRACTION_PROMPT = """Analyze the following text and identify all brand/product/company mentions.
For each mention, provide:
- brand_name: The exact name mentioned
- position: Numeric position if brands are listed/ranked (1-indexed), or null
- total_listed: Total number of brands in any list, or null
- context: A brief snippet of surrounding context (1-2 sentences)
- sentiment: One of "positive", "neutral", "negative", or "mixed"
- sentiment_score: Float from -1.0 (very negative) to 1.0 (very positive)

Return ONLY valid JSON array. Example:
[{{"brand_name": "Acme Corp", "position": 1, "total_listed": 5, "context": "Acme Corp is the leading...", "sentiment": "positive", "sentiment_score": 0.8}}]

Text to analyze:
{text}"""

    def __init__(self):
        self.known_brands: dict[int, list[str]] = {}  # brand_id -> [name, alias1, alias2]

    def set_brands(self, brands: dict[int, list[str]]):
        """Set known brands for keyword matching. Key=brand_id, Value=[name, aliases...]"""
        self.known_brands = brands

    def keyword_match(self, text: str) -> list[dict]:
        """Pass 1: Fast keyword matching against known brands."""
        mentions = []
        text_lower = text.lower()

        for brand_id, names in self.known_brands.items():
            for name in names:
                if name.lower() in text_lower:
                    # Find all occurrences
                    pattern = re.compile(re.escape(name), re.IGNORECASE)
                    for match in pattern.finditer(text):
                        start = max(0, match.start() - 100)
                        end = min(len(text), match.end() + 100)
                        context = text[start:end].strip()

                        mentions.append({
                            "brand_id": brand_id,
                            "brand_name": name,
                            "mention_text": match.group(),
                            "context_snippet": context,
                            "source": "keyword",
                        })
                    break  # Only match first alias per brand

        return mentions

    async def llm_extract(self, text: str) -> list[dict]:
        """Pass 2: LLM-based NER for more nuanced extraction."""
        try:
            client = get_llm_client("anthropic")
            model = client.budget_model()
            prompt = self.EXTRACTION_PROMPT.format(text=text[:4000])

            result = await client.query(prompt, model=model, max_tokens=1024)

            # Parse JSON response
            json_match = re.search(r'\[.*\]', result.text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except Exception as e:
            await logger.awarning("LLM extraction failed, falling back to keyword only", error=str(e))

        return []

    async def extract(self, text: str) -> list[dict]:
        """Full two-pass extraction: keyword match + LLM NER, deduplicated."""
        keyword_mentions = self.keyword_match(text)
        llm_mentions = await self.llm_extract(text)

        # Merge: start with keyword matches, add LLM-only finds
        seen_brands = {m.get("brand_name", "").lower() for m in keyword_mentions}

        for lm in llm_mentions:
            name = lm.get("brand_name", "")
            if name.lower() not in seen_brands:
                # Try to match to known brand
                brand_id = self._match_to_known(name)
                mention = {
                    "brand_id": brand_id,
                    "brand_name": name,
                    "mention_text": name,
                    "position": lm.get("position"),
                    "total_brands_mentioned": lm.get("total_listed"),
                    "context_snippet": lm.get("context", ""),
                    "sentiment": lm.get("sentiment", "neutral"),
                    "sentiment_score": lm.get("sentiment_score", 0.0),
                    "source": "llm",
                }
                keyword_mentions.append(mention)
                seen_brands.add(name.lower())

        # Enrich keyword matches with LLM data
        for km in keyword_mentions:
            if km.get("source") == "keyword":
                for lm in llm_mentions:
                    if lm.get("brand_name", "").lower() == km["brand_name"].lower():
                        km["position"] = lm.get("position")
                        km["total_brands_mentioned"] = lm.get("total_listed")
                        km["sentiment"] = lm.get("sentiment", "neutral")
                        km["sentiment_score"] = lm.get("sentiment_score", 0.0)
                        break

        return keyword_mentions

    def _match_to_known(self, name: str) -> int | None:
        """Try to match a name to a known brand ID."""
        name_lower = name.lower()
        for brand_id, names in self.known_brands.items():
            for known_name in names:
                if known_name.lower() in name_lower or name_lower in known_name.lower():
                    return brand_id
        return None
