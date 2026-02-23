"""Full analysis pipeline: extract -> compare -> sentiment -> aggregate."""

import json
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from llmlens.core.database import async_session
from llmlens.core.logger import logger
from llmlens.models.brand import Brand
from llmlens.models.query import QueryExecution
from llmlens.models.result import LLMResponse, BrandMention, SentimentLabel, ComparisonType
from llmlens.models.analysis import VisibilitySnapshot
from llmlens.analysis.extractor import BrandExtractor
from llmlens.analysis.comparison import ComparisonAnalyzer
from llmlens.analysis.sentiment import SentimentClassifier
from llmlens.analysis.aggregator import StatisticalAggregator
from llmlens.analysis.recommendations import RecommendationEngine


class AnalysisPipeline:
    """Orchestrates the full analysis pipeline for a set of query executions."""

    def __init__(self):
        self.extractor = BrandExtractor()
        self.comparator = ComparisonAnalyzer()
        self.sentiment = SentimentClassifier()
        self.aggregator = StatisticalAggregator()
        self.recommender = RecommendationEngine()

    async def run(self, execution_ids: list[int]) -> dict:
        """Run full pipeline for the given execution IDs.

        Pipeline: extract mentions -> detect comparisons -> classify sentiment -> aggregate stats -> generate recommendations
        """
        async with async_session() as db:
            # Load brands for extraction
            brands_result = await db.execute(select(Brand).where(Brand.is_active == True))
            brands = brands_result.scalars().all()
            brand_map = {}
            for b in brands:
                names = [b.name]
                if b.aliases:
                    try:
                        names.extend(json.loads(b.aliases))
                    except (json.JSONDecodeError, TypeError):
                        pass
                brand_map[b.id] = names

            self.extractor.set_brands(brand_map)

            # Load responses
            resp_result = await db.execute(
                select(LLMResponse).where(LLMResponse.execution_id.in_(execution_ids))
            )
            responses = resp_result.scalars().all()

            await logger.ainfo(
                "Starting analysis pipeline",
                execution_ids=execution_ids,
                response_count=len(responses),
            )

            total_mentions = 0
            total_comparisons = 0

            for response in responses:
                # Step 1: Extract brand mentions
                mentions = await self.extractor.extract(response.response_text)

                # Step 2: Detect comparisons
                comparisons = await self.comparator.analyze(response.response_text, mentions)

                # Step 3: Classify sentiment (for mentions missing sentiment)
                mentions = await self.sentiment.classify_batch(mentions, response.response_text)

                # Step 4: Persist mentions
                for mention_data in mentions:
                    brand_id = mention_data.get("brand_id")
                    if brand_id is None:
                        continue

                    # Find comparison data for this brand
                    comp_data = self._find_comparison(brand_id, comparisons)

                    mention = BrandMention(
                        response_id=response.id,
                        brand_id=brand_id,
                        mention_text=mention_data.get("mention_text", ""),
                        position=mention_data.get("position"),
                        total_brands_mentioned=mention_data.get("total_brands_mentioned"),
                        sentiment=SentimentLabel(mention_data.get("sentiment", "neutral")),
                        sentiment_score=mention_data.get("sentiment_score"),
                        context_snippet=mention_data.get("context_snippet"),
                        comparison_type=ComparisonType(comp_data["type"]) if comp_data else ComparisonType.NONE,
                        comparison_winner=comp_data.get("is_winner") if comp_data else None,
                        comparison_positioning=comp_data.get("positioning") if comp_data else None,
                        compared_against_brand_ids=json.dumps(comp_data["against_ids"]) if comp_data and comp_data.get("against_ids") else None,
                        decision_factors=json.dumps(comp_data["factors"]) if comp_data and comp_data.get("factors") else None,
                    )
                    db.add(mention)
                    total_mentions += 1

                total_comparisons += len(comparisons)

            await db.commit()

            # Step 5: Aggregate statistics
            # Group executions by provider/model
            exec_result = await db.execute(
                select(QueryExecution).where(QueryExecution.id.in_(execution_ids))
            )
            executions = exec_result.scalars().all()

            provider_models = set()
            for ex in executions:
                provider_models.add((ex.llm_provider, ex.llm_model))

            now = datetime.now(timezone.utc)
            earliest = min(ex.created_at for ex in executions) if executions else now
            snapshots_created = 0

            for brand in brands:
                for provider, model in provider_models:
                    snapshot = await self.aggregator.compute_snapshot(
                        db, brand.id, provider, model,
                        execution_ids, earliest, now,
                    )
                    db.add(snapshot)
                    snapshots_created += 1

            await db.commit()

            # Step 6: Generate recommendations for primary brand
            primary_brands = [b for b in brands if b.is_primary]
            recommendations_created = 0

            for pb in primary_brands:
                snap_result = await db.execute(
                    select(VisibilitySnapshot).where(
                        VisibilitySnapshot.brand_id == pb.id
                    ).order_by(VisibilitySnapshot.created_at.desc()).limit(20)
                )
                recent_snapshots = snap_result.scalars().all()
                recs = self.recommender.generate(pb.id, list(recent_snapshots))
                for rec in recs:
                    db.add(rec)
                    recommendations_created += 1

            await db.commit()

            await logger.ainfo(
                "Analysis pipeline completed",
                mentions=total_mentions,
                comparisons=total_comparisons,
                snapshots=snapshots_created,
                recommendations=recommendations_created,
            )

            return {
                "mentions_extracted": total_mentions,
                "comparisons_detected": total_comparisons,
                "snapshots_created": snapshots_created,
                "recommendations_generated": recommendations_created,
            }

    def _find_comparison(self, brand_id: int, comparisons: list[dict]) -> dict | None:
        """Find comparison data for a specific brand."""
        for comp in comparisons:
            a_id = comp.get("brand_a_id")
            b_id = comp.get("brand_b_id")

            if brand_id in (a_id, b_id):
                is_brand_a = brand_id == a_id
                winner_name = comp.get("winner", "")
                brand_a_name = comp.get("brand_a", "")

                return {
                    "type": comp.get("comparison_type", "direct"),
                    "is_winner": (winner_name.lower() == brand_a_name.lower()) == is_brand_a if winner_name else None,
                    "positioning": comp.get(f"positioning_{'a' if is_brand_a else 'b'}"),
                    "against_ids": [b_id if is_brand_a else a_id],
                    "factors": comp.get("decision_factors", []),
                }

        return None
