"""Comparison context detection and winner/positioning extraction."""

import json
import re
from llmlens.core.logger import logger
from llmlens.llm.registry import get_llm_client


class ComparisonAnalyzer:
    """Detects comparison contexts and extracts winner/positioning/decision factors."""

    COMPARISON_PROMPT = """Analyze the following text for brand comparisons.

For each comparison found, extract:
- brand_a: First brand being compared
- brand_b: Second brand being compared
- comparison_type: One of "direct" (X is better than Y), "feature" (X has better features), "price" (X is more affordable), "overall" (overall recommendation)
- winner: The brand that is recommended/preferred (or null if no clear winner)
- positioning_a: How brand_a is positioned (e.g., "premium", "budget-friendly", "feature-rich", "enterprise-grade")
- positioning_b: How brand_b is positioned
- decision_factors: List of factors that influenced the comparison (e.g., "price", "features", "ease of use", "support")

Return ONLY valid JSON array. If no comparisons found, return [].
Example:
[{{"brand_a": "Acme", "brand_b": "Rival", "comparison_type": "direct", "winner": "Acme", "positioning_a": "feature-rich", "positioning_b": "budget-friendly", "decision_factors": ["features", "support", "integrations"]}}]

Text:
{text}"""

    async def analyze(self, text: str, mentioned_brands: list[dict]) -> list[dict]:
        """Detect comparisons and extract structured data."""
        if len(mentioned_brands) < 2:
            return []

        try:
            client = get_llm_client("anthropic")
            model = client.budget_model()
            prompt = self.COMPARISON_PROMPT.format(text=text[:4000])
            result = await client.query(prompt, model=model, max_tokens=1024)

            json_match = re.search(r'\[.*\]', result.text, re.DOTALL)
            if json_match:
                comparisons = json.loads(json_match.group())
                return self._enrich_with_brand_ids(comparisons, mentioned_brands)
        except Exception as e:
            await logger.awarning("Comparison analysis failed", error=str(e))

        return []

    def _enrich_with_brand_ids(
        self, comparisons: list[dict], mentions: list[dict]
    ) -> list[dict]:
        """Map brand names in comparisons back to brand IDs."""
        name_to_id = {}
        for m in mentions:
            if m.get("brand_id"):
                name_to_id[m["brand_name"].lower()] = m["brand_id"]

        for comp in comparisons:
            a_name = comp.get("brand_a", "").lower()
            b_name = comp.get("brand_b", "").lower()
            comp["brand_a_id"] = self._fuzzy_match(a_name, name_to_id)
            comp["brand_b_id"] = self._fuzzy_match(b_name, name_to_id)

        return comparisons

    def _fuzzy_match(self, name: str, name_to_id: dict[str, int]) -> int | None:
        """Fuzzy match a brand name to known IDs."""
        if name in name_to_id:
            return name_to_id[name]
        for known, bid in name_to_id.items():
            if name in known or known in name:
                return bid
        return None
