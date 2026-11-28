"""Explicit project-mode to visual-language routing. No keyword or prose guessing."""
STYLE_BY_CONTENT_MODE = {
    "character_narrative": "stickman3d",
    "stickman_story": "stickman3d",
    "legacy_stick_2d": "stick",
    "cinematic_documentary": "documentary",
    "data_explainer": "infographic",
    "news_analysis": "news",
    "spatial_explainer": "spatial3d",
    "product_visualization": "spatial3d",
    "abstract_visual": "spatial3d",
}
SUPPORTED_STYLES = set(STYLE_BY_CONTENT_MODE.values()) | {"stick", "documentary", "infographic", "news", "spatial3d", "stickman3d"}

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
        return "stickman3d"
    raise ValueError("style auto needs director.content_mode or director.visual_language, or a manual --style. The factory will not guess from script wording.")


def resolve_scene_styles(story, requested):
    """Resolve explicit renderer choices for each scene, without guessing from narration."""
    try:
        fallback = resolve_style(story, requested)
    except ValueError:
        scenes = story.get("scenes") or []
        values = [scene.get("visual_language") for scene in scenes]
        if not scenes or not all(value in SUPPORTED_STYLES for value in values):
            raise
        fallback = values[0]
    scenes = story.get("scenes") or []
    if not scenes:
        raise ValueError("story must contain scenes")
    plan = []
    for i, scene in enumerate(scenes):
        selected = scene.get("visual_language") or fallback
        if selected not in SUPPORTED_STYLES:
            raise ValueError(
                f"scenes[{i}].visual_language '{selected}' is not supported; "
                f"choose one of: {', '.join(sorted(SUPPORTED_STYLES))}"
            )
        plan.append(selected)
    return fallback, plan
