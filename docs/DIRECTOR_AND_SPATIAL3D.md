# Multi-format director and spatial 3D

Video Factory is not one story template. Each project has an explicit **content mode**, a **visual language**, and a sequence of shots designed for the material.

## Content modes and default visual languages

| content_mode | Default style | Typical material |
|---|---|---|
| `character_narrative` | `stick` | Character performance, dialogue, choices and relationships |
| `cinematic_documentary` | `documentary` | Visual essays, documentary context and atmosphere |
| `data_explainer` | `infographic` | Statistics, comparisons, processes and systems |
| `news_analysis` | `news` | Headlines, briefings and editorial analysis |
| `spatial_explainer` | `spatial3d` | Networks, mechanisms, spatial concepts and science |
| `product_visualization` | `spatial3d` | Product/object demonstrations |
| `abstract_visual` | `spatial3d` | Non-literal concepts, motion and form |

Set project metadata in the story:

```json
"director": {
  "content_mode": "spatial_explainer",
  "visual_language": "auto",
  "world": "space",
  "variation": "high"
}
```

Use `--style auto`. An explicit `director.visual_language` takes precedence over the content-mode default; a manual CLI style takes precedence over auto. If metadata is absent or unknown, auto mode stops with an actionable error. It does not guess from a script keyword.

## Spatial 3D renderer

The `spatial3d` style creates primitive meshes, applies 3D transforms, projects them through a perspective camera, shades their faces and rasterizes the resulting polygons. Canvas2D performs the rasterization; a GPU and external model package are not required.

A shot uses a world, camera and object list:

```json
{
  "type": "spatial3d",
  "from": 0,
  "world": "space",
  "title": "Connected nodes",
  "camera": {
    "position": [0, 5, 12],
    "target": [0, 1, 0],
    "fov": 48,
    "motion": "orbit"
  },
  "objects": [
    {
      "id": "core",
      "shape": "sphere",
      "position": [0, 1, 0],
      "scale": [1, 1, 1],
      "color": "#62d6cb",
      "motion": "pulse",
      "label": "Core"
    }
  ]
}
```

**Primitives:** cube, sphere, cylinder, cone, torus, plane and pyramid.

**World presets:** space, studio, city, room, forest, gallery, abstract and void. Every shot can change the environment, camera and object arrangement. This avoids locking one subject into a single place or composition.

**Object motion:** spin, spin_x, float, pulse and orbit.

**Camera motion:** static, orbit, dolly_in, dolly_out and crane.

The included demo `stories/demos/network_paths_3d.json` is a non-story systems explainer. It shifts through abstract, space, city and gallery environments.

## Boundaries

This is a procedural polygon-mesh renderer, not a full DCC or physical simulation system. Imported GLB/FBX models, skeletal animation, inverse kinematics, cloth/fluid simulation, collision physics, ray tracing and physically based materials are not implemented. The current CLI selects one renderer for an entire output; per-shot switching and compositing across renderer families remain future work.

## Verify

```bash
python3 vf.py validate --story stories/demos/network_paths_3d.json --style auto
python3 vf.py lint --story stories/demos/network_paths_3d.json --style auto --platform generic
python3 vf.py render --story stories/demos/network_paths_3d.json --style auto --placeholder-voice --out build/network_paths_3d
```

Validation checks structure, not visual quality. The contact sheet and actual playback still require review.


## Scene-level renderer switching

A project can mix visual languages scene by scene using `scenes[].visual_language`. For example, an infographic hook can lead into a spatial 3D explanation, then a documentary environment and a news-style summary. This is renderer selection on a shared timeline, not separate videos stitched together: phrase timing, subtitle indexing, narration, audio mix and final encoding remain continuous. The documentary WebGL canvas is isolated and composited into the final 2D output canvas.

If a scene omits `visual_language`, it inherits the project fallback. `--style auto` accepts a complete explicit per-scene plan when no project fallback is supplied. No content-language guesses are made. Renderer changes currently use direct cuts; cross-renderer dissolves and per-shot transition graphs remain future work.
