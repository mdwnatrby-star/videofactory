"""Explicit project-mode to visual-language routing. No keyword or prose guessing."""
STYLE_BY_CONTENT_MODE = {
    "character_narrative": "stick",
    "cinematic_documentary": "documentary",
    "data_explainer": "infographic",
    "news_analysis": "news",
    "spatial_explainer": "spatial3d",
    "product_visualization": "spatial3d",
    "abstract_visual": "spatial3d",
}
SUPPORTED_STYLES = set(STYLE_BY_CONTENT_MODE.values()) | {"stick", "documentary", "infographic", "news", "spatial3d"}

def resolve_style(story, requested):
    if requested != "auto":
        if requested not in SUPPORTED_STYLES:
            raise ValueError(f"unknown style '{requested}'")
        return requested
    director = story.get("director") or {}
    visual_language = director.get("visual_language")
    if visual_language and visual_language != "auto":
        if visual_language not in SUPPORTED_STYLES:
            raise ValueError(f"director.visual_language '{visual_language}' is not supported")
        return visual_language
    mode = director.get("content_mode")
    if mode:
        if mode not in STYLE_BY_CONTENT_MODE:
            raise ValueError(f"unknown director.content_mode '{mode}'. Choose: {', '.join(sorted(STYLE_BY_CONTENT_MODE))}")
        return STYLE_BY_CONTENT_MODE[mode]
    kinds = {s.get("type") for s in story.get("scenes", [])}
    if "spatial3d" in kinds:
        return "spatial3d"
    if kinds and kinds <= {"stick"} and story.get("cast") and story.get("beats"):
        return "stick"
    raise ValueError("style auto needs director.content_mode or director.visual_language, or a manual --style. The factory will not guess from script wording.")
