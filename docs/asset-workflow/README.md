# Asset image wrapper and repeatable production workflow

Start in the Project Rebirth repository. This wrapper is now real; it needs Python 3.9+ and uses the standard library. No pip installation, MCP server, shell-profile modification or global installation is required.

## Private key setup

The wrapper reads only the exported `OPENAI_API_KEY` environment variable. It never reads `.zshrc`, sources shell scripts, accepts keys as arguments, prints the key, or puts it in request records. Your interactive zsh terminal should already export it. A GUI agent may need to be launched from that terminal to inherit it. Do not copy the key into agent instructions, chat, logs or project files.

Run this in a normal terminal to check locally, without a network call:

```sh
./tools/asset-image doctor
```

Optionally check that the exact model is visible to your API project:

```sh
./tools/asset-image doctor --check-access
```

This is a read-only model lookup, not a paid image request. Visibility does not prove generation permissions, verification, billing or remaining quota. If the key is missing, use your normal interactive terminal; the wrapper intentionally does not inspect your credentials file. Do not use `env`, `printenv`, shell tracing or `cat ~/.zshrc` to diagnose credentials in agent logs.

## Sunburst lock

Every request uses `gpt-image-2.5-sunburst-2026-09-08`. There is no model argument, environment override, alternate provider or fallback. If that snapshot becomes unavailable, stop and ask the owner before changing the source constant. Claude/Codex directs the work; Sunburst creates/edits the image. The wrapper's lock is not an account-wide access policy and cannot prevent an agent from bypassing the wrapper; agents must follow the instructions below.

The host is fixed to `https://api.openai.com/v1`; redirects and ambient proxy settings are disabled. HTTP errors are summarised without logging their bodies or request headers. There are no automatic retries, including after a timeout that might already have been charged.

## Generate a concept

These commands use the included example brief. Without `--execute`, they only validate inputs and print a summary; they make no API calls or files:

```sh
./tools/asset-image generate \
  --brief docs/asset-workflow/boiler-example.md \
  --style docs/asset-workflow/style.md \
  --output .asset-image/boiler/v1.png
```

After approval to spend on this image, repeat with `--execute`:

```sh
./tools/asset-image generate \
  --brief docs/asset-workflow/boiler-example.md \
  --style docs/asset-workflow/style.md \
  --output .asset-image/boiler/v1.png \
  --execute
```

This makes ONE paid request and produces the PNG plus `v1.png.json`. The private JSON records the exact prompt, settings, model, input image paths/hashes, output hash, timestamps and API token usage. It does not estimate a dollar cost. Reference images are not duplicated: preserve the originals if you want to recreate the inputs. Image generation is not bit-for-bit deterministic, even with the same snapshot and prompt.

Optional repeatable `--reference path/to/approved.png` supplies style/design images. With references, generation uses the Images edits endpoint. Only the explicitly supplied text/images are uploaded; neither the repository nor conversation is uploaded automatically.

## Edit an approved concept

```sh
./tools/asset-image edit \
  --image .asset-image/boiler/v1.png \
  --instructions docs/asset-workflow/revision-example.md \
  --output .asset-image/boiler/v2.png \
  --execute
```

`--image` can repeat for additional references; first image is the target by convention (state this in the instructions). Always supply a NEW output filename. The tool refuses existing images, records and output symlinks. Failed/interrupted requests leave a journal and possibly an empty/partial image; inspect them and API usage before deliberately trying a new version. Never retry blindly.

Defaults: one 1536×1024 PNG, medium quality, opaque background. `--quality low|medium|high|xhigh|max`, `--size WIDTHxHEIGHT`, `--background opaque|transparent|auto`. Prefer low for exploratory drafts and approve higher settings deliberately. Maximum eight references, 20 MiB each, 40 MiB total; PNG/JPEG/WebP only. Prompt limit: 32,000 characters. No masks or image-to-3D generation in this wrapper.

## Instructions for Claude, Codex and other agents

1. Read this document and `style.md`. Use only this wrapper for generated concepts; do not substitute another image tool/model or modify the model lock without owner approval.
2. Write an asset brief: gameplay purpose, real-world mechanism, footprint and orientation, human scale, entry/work clearances, exact ports, materials, animated parts and forbidden features. Use `brief-template.md`.
3. Research unfamiliar machinery from credible engineering/manufacturer sources. Generated concepts are visual references, not engineering evidence.
4. Agree the number/quality of concept requests before using `--execute`. One invocation makes one request; this tool does not enforce a cumulative project budget. Use dry runs first and stop on errors.
5. Show concepts for owner approval before modelling. Preserve prompts, references and all revisions. Do not repeatedly regenerate unchanged concepts.
6. Read [the Blender → Godot playbook](blender.md) and the closest worked example. Build approved geometry using the existing `tools/blender/` helpers and `./tools/asset-build`. Preserve editable `.blend` files; export runtime GLB with explicit metre scale, pivot, ports and LODs. Image generation does not produce a finished 3D asset.
7. Validate bounds, entry/work access, port alignment in all four rotations, material count, triangle/texture budgets, mipmaps and duplicate geometry. Check physical connections, unsupported structures and intersections from multiple views.
8. Render in Godot as well as Blender; `./tools/asset-preview` does this in an isolated project copy and produces a standard review sheet (see the playbook's review section). Review at close/medium/far zoom and ordinary game lighting. Use `review-template.md` for concrete findings; do not claim an independent review if the author performed it. A score alone is not approval.
9. Iterate against the recorded defects within an agreed iteration limit. Ask before expanding scope or spending beyond the agreed image count. Never loosen acceptance criteria to make an asset pass.
10. Integrate approved assets and catalogue/port updates, run relevant tests, preserve saves/unrelated work, and show the actual in-game result. Keep a recoverable previous version. Concept approval and final integration approval are separate steps.

## Blender modelling, animation and installation

The [Blender playbook](blender.md) includes dependency setup, a runnable builder scaffold, exact build/export/test commands, coordinate/port conventions, material and LOD contracts, and a staged installation checklist. Its four source-backed worked examples are the [copper retort](examples/retort.md), [animated casting mould](examples/casting.md), [magnetic generator](examples/generator.md) and [two workshop tiers](examples/workshops.md).

How a new module gets its research gate and provisional cost is in [promotion-rules.md](promotion-rules.md). Batch rules for candidate modules (shared brief, build instructions, visual technology levels, adversarial reviewer protocol, owner feedback standard, coordinator log and checks) are versioned in [batches/modules-1/](batches/modules-1/README.md).

`./tools/asset-build` rebuilds those examples (or the teaching template) into NEW staging folders. It does not promote them into the game. `asset-image` remains the separate, Sunburst-only concept-image tool.

This document defines the workflow; it is not an autonomous scheduler, multi-agent orchestrator or automatic image-to-Blender conversion service. The project root `CLAUDE.md` and `AGENTS.md` point agents here.

## Offline verification

```sh
python3 -m unittest discover -s tools/asset_image -p 'test_*.py' -v
```

All API calls in this suite are mocked; it uses a fake credential and never spends credits. A real generation/edit smoke test must be explicitly approved and run separately.

## Official references

- [Images API guide](https://developers.openai.com/api/docs/guides/image-generation)
- [Sunburst model and dated snapshot](https://developers.openai.com/api/docs/models/gpt-image-2.5-sunburst)
- [API key setup](https://developers.openai.com/api/docs/quickstart)

Generated drafts under `.asset-image/` are ignored by Git and Godot. Keep keys in the user's existing private environment, not in this directory. Request records contain design prompts and should be reviewed before sharing.

Shared material roles, guarded assignments and sprite preview settings: [industrial finishes](industrial-finishes.md).
