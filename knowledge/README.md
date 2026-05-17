# AI Content Engine — Knowledge Vault

This directory is both:
1. An **Obsidian vault** — open this folder in Obsidian for graph view, search, and manual editing
2. A **machine-readable knowledge base** — the engine reads from these files when generating scripts

## Structure

- `hooks/` — Viral opening lines organized by style
- `formats/` — Proven video structures and templates
- `competitors/` — Notes on channels you're studying
- `analytics/` — Auto-generated performance logs (don't edit manually)
- `prompts/` — System prompts and script templates for the AI
- `ideas/` — Your daily content ideas

## How It Works

When the Script Agent generates a script, it pulls from:
- Random hooks from `hooks/`
- The format template matching the content type
- Any prompt templates from `prompts/`

When a video finishes processing, the engine auto-logs results to `analytics/`.

Over time, this vault becomes your competitive advantage — a growing dataset of what actually works.
