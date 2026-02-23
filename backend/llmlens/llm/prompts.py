"""Typed prompt templates for brand monitoring queries."""

from dataclasses import dataclass


@dataclass
class PromptTemplate:
    name: str
    template: str
    query_type: str
    description: str


COMPARISON_PROMPT = PromptTemplate(
    name="direct_comparison",
    template="Compare {brand_a} vs {brand_b} for {use_case}. Which would you recommend and why?",
    query_type="comparison",
    description="Direct head-to-head comparison between two brands",
)

RECOMMENDATION_PROMPT = PromptTemplate(
    name="recommendation",
    template="What is the best {category} tool for {use_case}? List the top options with pros and cons.",
    query_type="recommendation",
    description="General recommendation query for a category",
)

WHICH_TO_CHOOSE_PROMPT = PromptTemplate(
    name="which_to_choose",
    template="I'm deciding between {brand_a} and {brand_b} for {use_case}. Which should I choose?",
    query_type="which_to_choose",
    description="Decision-oriented comparison (mirrors Google AI Mode 'Which to Choose')",
)

PROS_CONS_PROMPT = PromptTemplate(
    name="pros_cons",
    template="What are the pros and cons of {brand}? Be specific about strengths and weaknesses.",
    query_type="pros_cons",
    description="Single-brand strengths/weaknesses analysis",
)

BUYER_GUIDE_PROMPT = PromptTemplate(
    name="buyer_guide",
    template="I need a {category} solution for {use_case}. What are my options? Compare the leading providers.",
    query_type="buyer_guide",
    description="Buyer's guide style query that should surface multiple brands",
)

GENERAL_QUERY_PROMPT = PromptTemplate(
    name="general",
    template="{query}",
    query_type="general",
    description="Custom user-defined query",
)

ALL_TEMPLATES = [
    COMPARISON_PROMPT,
    RECOMMENDATION_PROMPT,
    WHICH_TO_CHOOSE_PROMPT,
    PROS_CONS_PROMPT,
    BUYER_GUIDE_PROMPT,
    GENERAL_QUERY_PROMPT,
]

TEMPLATES_BY_TYPE = {t.query_type: t for t in ALL_TEMPLATES}


def render_prompt(template: PromptTemplate, variables: dict[str, str]) -> str:
    """Render a prompt template with given variables."""
    return template.template.format(**variables)
