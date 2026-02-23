"""Rules-based recommendation engine."""

import json
from llmlens.models.analysis import Recommendation, RecommendationPriority, VisibilitySnapshot


class RecommendationEngine:
    """Generates actionable recommendations from visibility data."""

    def generate(
        self, brand_id: int, snapshots: list[VisibilitySnapshot]
    ) -> list[Recommendation]:
        """Generate recommendations from current visibility snapshots."""
        recommendations = []

        if not snapshots:
            return recommendations

        # Rule 1: Low overall visibility
        avg_appearance = sum(s.appearance_frequency for s in snapshots) / len(snapshots)
        if avg_appearance < 0.5:
            recommendations.append(Recommendation(
                brand_id=brand_id,
                title="Low overall visibility across LLMs",
                description=f"Your brand appears in only {avg_appearance*100:.0f}% of relevant queries on average. "
                           f"This suggests limited brand recognition in LLM training data.",
                priority=RecommendationPriority.HIGH,
                category="visibility",
                evidence=json.dumps({"avg_appearance_rate": round(avg_appearance, 3)}),
                suggested_actions=json.dumps([
                    "Increase web presence with authoritative, structured content",
                    "Publish comparison guides on high-authority domains",
                    "Ensure consistent brand naming across all platforms",
                    "Create SEO-optimized product pages with schema markup",
                ]),
            ))

        # Rule 2: Low win rate
        comparison_snapshots = [s for s in snapshots if s.comparison_total > 0]
        if comparison_snapshots:
            avg_win_rate = (
                sum(s.win_rate for s in comparison_snapshots) / len(comparison_snapshots)
            )
            if avg_win_rate < 0.4:
                recommendations.append(Recommendation(
                    brand_id=brand_id,
                    title="Losing most head-to-head comparisons",
                    description=f"Win rate is {avg_win_rate*100:.0f}% across LLM comparisons. "
                               f"Competitors are being favored in direct matchups.",
                    priority=RecommendationPriority.HIGH,
                    category="comparison",
                    evidence=json.dumps({"avg_win_rate": round(avg_win_rate, 3)}),
                    suggested_actions=json.dumps([
                        "Analyze which decision factors competitors win on",
                        "Create content highlighting your competitive advantages",
                        "Address common objections found in LLM responses",
                    ]),
                ))

        # Rule 3: High negative sentiment
        sentiment_snapshots = [s for s in snapshots if s.positive_pct + s.neutral_pct + s.negative_pct > 0]
        if sentiment_snapshots:
            avg_negative = sum(s.negative_pct for s in sentiment_snapshots) / len(sentiment_snapshots)
            if avg_negative > 0.25:
                recommendations.append(Recommendation(
                    brand_id=brand_id,
                    title="Elevated negative sentiment in LLM responses",
                    description=f"Negative sentiment is {avg_negative*100:.0f}% on average. "
                               f"LLMs may be surfacing negative reviews or known issues.",
                    priority=RecommendationPriority.MEDIUM,
                    category="sentiment",
                    evidence=json.dumps({"avg_negative_pct": round(avg_negative, 3)}),
                    suggested_actions=json.dumps([
                        "Audit negative mentions to identify recurring themes",
                        "Address product issues mentioned in negative contexts",
                        "Increase positive review presence on authoritative sites",
                    ]),
                ))

        # Rule 4: Provider-specific visibility gaps
        providers = {}
        for s in snapshots:
            if s.llm_provider not in providers:
                providers[s.llm_provider] = []
            providers[s.llm_provider].append(s.appearance_frequency)

        provider_avgs = {p: sum(v)/len(v) for p, v in providers.items()}
        if len(provider_avgs) >= 2:
            best_provider = max(provider_avgs, key=provider_avgs.get)
            worst_provider = min(provider_avgs, key=provider_avgs.get)
            gap = provider_avgs[best_provider] - provider_avgs[worst_provider]

            if gap > 0.15:
                recommendations.append(Recommendation(
                    brand_id=brand_id,
                    title=f"Low visibility on {worst_provider.title()} compared to {best_provider.title()}",
                    description=f"Visibility on {worst_provider.title()} ({provider_avgs[worst_provider]*100:.0f}%) "
                               f"is {gap*100:.0f}pp lower than {best_provider.title()} ({provider_avgs[best_provider]*100:.0f}%).",
                    priority=RecommendationPriority.MEDIUM,
                    category="visibility",
                    evidence=json.dumps({
                        f"{worst_provider}_appearance": round(provider_avgs[worst_provider], 3),
                        f"{best_provider}_appearance": round(provider_avgs[best_provider], 3),
                        "gap": round(gap, 3),
                    }),
                    suggested_actions=json.dumps([
                        f"Investigate {worst_provider.title()}'s training data sources",
                        f"Increase presence on platforms indexed by {worst_provider.title()}",
                    ]),
                ))

        # Rule 5: Poor positioning
        positioning_counts: dict[str, int] = {}
        for s in snapshots:
            if s.top_positioning_labels:
                try:
                    labels = json.loads(s.top_positioning_labels)
                    for label in labels:
                        positioning_counts[label] = positioning_counts.get(label, 0) + 1
                except (json.JSONDecodeError, TypeError):
                    pass

        negative_positions = ["budget", "basic", "limited", "outdated", "legacy"]
        negative_found = [p for p in positioning_counts if any(neg in p.lower() for neg in negative_positions)]
        if negative_found:
            recommendations.append(Recommendation(
                brand_id=brand_id,
                title="Negative positioning labels detected",
                description=f"LLMs are positioning your brand as: {', '.join(negative_found)}. "
                           f"This may not align with your desired brand image.",
                priority=RecommendationPriority.MEDIUM,
                category="positioning",
                evidence=json.dumps({"negative_labels": negative_found}),
                suggested_actions=json.dumps([
                    "Create content emphasizing premium/modern positioning",
                    "Update product messaging to counter negative perceptions",
                ]),
            ))

        return recommendations
