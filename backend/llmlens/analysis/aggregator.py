"""Statistical aggregation engine with Wilson score confidence intervals."""

import math
from datetime import datetime, timezone
from collections import defaultdict

from sqlalchemy import select, func as sa_func
from sqlalchemy.ext.asyncio import AsyncSession

from llmlens.models.result import BrandMention, LLMResponse, SentimentLabel
from llmlens.models.analysis import VisibilitySnapshot


class StatisticalAggregator:
    """Computes probabilistic metrics with Wilson score confidence intervals."""

    @staticmethod
    def wilson_score(successes: int, total: int, z: float = 1.96) -> tuple[float, float, float]:
        """Compute Wilson score confidence interval.

        Returns (proportion, ci_lower, ci_upper).
        """
        if total == 0:
            return 0.0, 0.0, 0.0

        p = successes / total
        denominator = 1 + z**2 / total
        center = (p + z**2 / (2 * total)) / denominator
        margin = z * math.sqrt((p * (1 - p) + z**2 / (4 * total)) / total) / denominator

        return p, max(0.0, center - margin), min(1.0, center + margin)

    @staticmethod
    def mean_ci(values: list[float], z: float = 1.96) -> tuple[float, float, float]:
        """Compute confidence interval for a mean."""
        if not values:
            return 0.0, 0.0, 0.0

        n = len(values)
        mean = sum(values) / n

        if n < 2:
            return mean, mean, mean

        variance = sum((x - mean) ** 2 for x in values) / (n - 1)
        std_err = math.sqrt(variance / n)
        margin = z * std_err

        return mean, mean - margin, mean + margin

    async def compute_snapshot(
        self,
        db: AsyncSession,
        brand_id: int,
        provider: str,
        model: str,
        execution_ids: list[int],
        period_start: datetime,
        period_end: datetime,
    ) -> VisibilitySnapshot:
        """Compute a full visibility snapshot for a brand on a specific LLM."""

        # Get all responses for these executions
        resp_query = select(LLMResponse).where(
            LLMResponse.execution_id.in_(execution_ids),
            LLMResponse.provider == provider,
            LLMResponse.model == model,
        )
        result = await db.execute(resp_query)
        responses = result.scalars().all()
        total_responses = len(responses)

        if total_responses == 0:
            return self._empty_snapshot(brand_id, provider, model, period_start, period_end)

        response_ids = [r.id for r in responses]

        # Get all mentions for this brand in these responses
        mention_query = select(BrandMention).where(
            BrandMention.response_id.in_(response_ids),
            BrandMention.brand_id == brand_id,
        )
        result = await db.execute(mention_query)
        mentions = result.scalars().all()

        # Get ALL mentions in these responses (for SoV calculation)
        all_mention_query = select(BrandMention).where(
            BrandMention.response_id.in_(response_ids),
        )
        result = await db.execute(all_mention_query)
        all_mentions = result.scalars().all()

        # --- Appearance frequency ---
        responses_with_mention = len(set(m.response_id for m in mentions))
        app_freq, app_ci_lower, app_ci_upper = self.wilson_score(
            responses_with_mention, total_responses
        )

        # --- Average position ---
        positions = [m.position for m in mentions if m.position is not None]
        avg_pos, pos_ci_lower, pos_ci_upper = self.mean_ci(positions) if positions else (None, None, None)

        # --- Share of Voice ---
        total_brand_mentions = len(all_mentions)
        brand_mentions_count = len(mentions)
        sov, sov_lower, sov_upper = self.wilson_score(
            brand_mentions_count, total_brand_mentions
        ) if total_brand_mentions > 0 else (0.0, 0.0, 0.0)

        # --- Win rate ---
        comparison_mentions = [m for m in mentions if m.comparison_winner is not None]
        wins = sum(1 for m in comparison_mentions if m.comparison_winner is True)
        comp_total = len(comparison_mentions)
        losses = comp_total - wins
        win_rate, wr_lower, wr_upper = self.wilson_score(wins, comp_total)

        # --- Sentiment distribution ---
        sentiment_counts: dict[str, int] = defaultdict(int)
        for m in mentions:
            sentiment_counts[m.sentiment.value if isinstance(m.sentiment, SentimentLabel) else str(m.sentiment)] += 1

        total_sentiments = sum(sentiment_counts.values())
        positive_pct = sentiment_counts.get("positive", 0) / total_sentiments if total_sentiments > 0 else 0
        neutral_pct = sentiment_counts.get("neutral", 0) / total_sentiments if total_sentiments > 0 else 0
        negative_pct = sentiment_counts.get("negative", 0) / total_sentiments if total_sentiments > 0 else 0

        # --- Positioning labels ---
        positioning_counts: dict[str, int] = defaultdict(int)
        for m in mentions:
            if m.comparison_positioning:
                positioning_counts[m.comparison_positioning] += 1
        top_positioning = sorted(positioning_counts, key=positioning_counts.get, reverse=True)[:5]

        # --- Decision factors ---
        factor_counts: dict[str, int] = defaultdict(int)
        for m in mentions:
            if m.decision_factors:
                try:
                    import json
                    factors = json.loads(m.decision_factors)
                    for f in factors:
                        factor_counts[f] += 1
                except (json.JSONDecodeError, TypeError):
                    pass
        top_factors = sorted(factor_counts, key=factor_counts.get, reverse=True)[:5]

        import json as json_module

        return VisibilitySnapshot(
            brand_id=brand_id,
            llm_provider=provider,
            llm_model=model,
            period_start=period_start,
            period_end=period_end,
            total_queries=total_responses,
            appearances=responses_with_mention,
            appearance_frequency=app_freq,
            appearance_ci_lower=app_ci_lower,
            appearance_ci_upper=app_ci_upper,
            avg_position=avg_pos,
            position_ci_lower=pos_ci_lower,
            position_ci_upper=pos_ci_upper,
            share_of_voice=sov,
            sov_ci_lower=sov_lower,
            sov_ci_upper=sov_upper,
            comparison_wins=wins,
            comparison_losses=losses,
            comparison_total=comp_total,
            win_rate=win_rate,
            win_rate_ci_lower=wr_lower,
            win_rate_ci_upper=wr_upper,
            positive_pct=positive_pct,
            neutral_pct=neutral_pct,
            negative_pct=negative_pct,
            top_positioning_labels=json_module.dumps(top_positioning) if top_positioning else None,
            top_decision_factors=json_module.dumps(top_factors) if top_factors else None,
        )

    def _empty_snapshot(
        self, brand_id: int, provider: str, model: str,
        period_start: datetime, period_end: datetime,
    ) -> VisibilitySnapshot:
        return VisibilitySnapshot(
            brand_id=brand_id,
            llm_provider=provider,
            llm_model=model,
            period_start=period_start,
            period_end=period_end,
        )
