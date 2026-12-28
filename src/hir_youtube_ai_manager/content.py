"""Deterministic offline content briefs; no external provider or copyrighted asset use."""

import re


def slug(topic: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")


def build_content_brief(topic: str) -> dict:
    topic = topic.strip()
    if not topic:
        raise ValueError("topic must not be empty")

    keywords = [word for word in re.findall(r"[A-Za-z0-9]+", topic.lower()) if len(word) > 2][:6]
    title = f"{topic}: A Clear Beginner's Explanation"
    return {
        "script": {
            "status": "template_generated_requires_edit",
            "hook": f"Have you ever wondered {topic.lower()}? Here is the clear explanation.",
            "outline": [
                "Learning goal and 20-second hook",
                "Key concept explained with a simple analogy",
                "Worked example or visual demonstration",
                "Common misconceptions",
                "Summary and source citations",
            ],
            "avoid": ["unsupported claims", "guaranteed outcomes", "copied scripts"],
        },
        "metadata": {
            "title_candidates": [title, f"How {topic} Works (Explained Simply)", f"{topic} Explained in 5 Minutes"],
            "description_template": (
                f"In this explainer, we break down {topic} in a clear, beginner-friendly way.\n\n"
                "Sources: [add verified sources]\n"
                "Timestamps: [add chapters]\n"
                "Educational use only."
            ),
            "hashtags": [f"#{word}" for word in keywords[:5]],
            "chapters": ["0:00 Introduction", "0:20 Core explanation", "2:30 Example", "4:00 Summary"],
        },
        "thumbnail": {
            "status": "brief_generated_requires_design",
            "variants": [
                {"text": topic[:28], "visual": "One clean central visual + simple diagram", "style": "high contrast"},
                {"text": "EXPLAINED", "visual": "Before/after or process arrow", "style": "minimal"},
                {"text": "HOW?", "visual": "Question prompt plus topic object", "style": "bold"},
            ],
            "copyright": "Use original or properly licensed assets only",
        },
    }
