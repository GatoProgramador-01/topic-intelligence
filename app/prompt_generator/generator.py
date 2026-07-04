from app.models.topic import ScoredTopic


def generate_prompt(topic: ScoredTopic) -> str:
    """Generate a ready-to-use prompt for medium-agent-factory's /pipeline/run endpoint."""
    enrichment = topic.enrichment

    if enrichment:
        facts_block = "\n".join(f"- {f}" for f in enrichment.key_facts)
        grounding = (
            f"Context: {enrichment.summary}\n\n"
            f"Key facts to incorporate:\n{facts_block}\n\n"
            f"Suggested angle: {enrichment.suggested_angle}\n"
            f"Target audience: {enrichment.target_audience}"
        )
        custom_topic = (
            f"{topic.title} — {enrichment.suggested_angle}"
        )
    else:
        grounding = f"Niche: {topic.niche.value.replace('_', ' ').title()}"
        custom_topic = topic.title

    prompt = (
        f"Topic: {custom_topic}\n\n"
        f"Niche: {topic.niche.value.replace('_', ' ').title()}\n\n"
        f"{grounding}"
    )
    return prompt.strip()


def build_pipeline_payload(topic: ScoredTopic) -> dict:
    """Return the exact JSON body for POST /pipeline/run in medium-agent-factory."""
    enrichment = topic.enrichment
    grounding_parts = []

    if enrichment:
        grounding_parts.append(f"Context: {enrichment.summary}")
        if enrichment.key_facts:
            facts = "\n".join(f"- {f}" for f in enrichment.key_facts)
            grounding_parts.append(f"Key facts:\n{facts}")
        grounding_parts.append(f"Suggested angle: {enrichment.suggested_angle}")
        grounding_parts.append(f"Target audience: {enrichment.target_audience}")

    return {
        "custom_topic": topic.title,
        "grounding_context": "\n\n".join(grounding_parts),
    }
