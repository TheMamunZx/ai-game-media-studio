#!/usr/bin/env python3
"""Create a small workspace scaffold for AI Game & Media Studio."""
from pathlib import Path
import argparse

DIRS = [
    "src/game",
    "src/rendering",
    "src/audio",
    "src/ui",
    "assets/textures",
    "assets/models",
    "assets/audio",
    "assets/shaders",
    "scenes",
    "build",
    "tests",
    "docs",
]

DOCS = {
    "architecture.md": """# Architecture - {name}

## Overview
Placeholder for system architecture documentation.

## Component Relationships
- Game systems: `src/game`
- Rendering systems: `src/rendering`
- Audio systems: `src/audio`
- User interface: `src/ui`

## Data Flow
To be documented.
""",
    "build-guide.md": """# Build Guide - {name}

## Build Outputs
Build artifacts are placed in `build/`.

## Instructions
Engine-specific build, test, and deployment steps go here.
""",
    "performance-report.md": """# Performance Report - {name}

## Metrics
Frame time, memory usage, load time, and audio/video synchronization targets.

## Optimization
Optimization techniques applied and known platform-specific considerations.
""",
}

README = """# {name}

Project created with ai-game-media-studio.

## Structure
- `src/` — game, rendering, audio, and UI source code
- `assets/` — textures, models, audio, and shaders
- `scenes/` — scene files
- `build/` — build outputs
- `tests/` — test files
- `docs/` — architecture, build guide, and performance report
"""

def main():
    p=argparse.ArgumentParser()
    p.add_argument("name", help="Project folder name")
    p.add_argument("--output", default=".")
    a=p.parse_args()
    safe=Path(a.name)
    if safe.is_absolute() or ".." in safe.parts:
        p.error("name must be a safe relative folder name")
    root=(Path(a.output).resolve()/safe).resolve()
    root.mkdir(parents=True,exist_ok=False)
    for d in DIRS:
        (root/d).mkdir(parents=True,exist_ok=True)
    for filename, template in DOCS.items():
        (root/"docs"/filename).write_text(template.format(name=safe.name),encoding="utf-8")
    (root/"README.md").write_text(README.format(name=safe.name),encoding="utf-8")
    print(root)
if __name__ == "__main__": main()
