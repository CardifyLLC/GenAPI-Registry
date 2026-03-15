# Contributing to GenAPI Registry

Thank you for helping build the most comprehensive registry of AI image & video generation APIs!

## How to Contribute

### Adding a New Provider

1. **Fork this repository** and create a new branch
2. **Create a YAML file** in `data/providers/` named `{slug}.yaml`
   - The slug must be lowercase, use hyphens only, and match the filename
   - Use an existing provider file as a template
3. **Fill in all required fields** (see schema below)
4. **Validate your file**: `python -m genapi_registry.sync.cli --validate-only`
5. **Submit a Pull Request** using the PR template

### Updating an Existing Provider

1. Find the provider's YAML file in `data/providers/`
2. Update the relevant fields
3. Set `meta.last_verified` to today's date
4. Submit a PR with a link to the source confirming the change

### Reporting Outdated Info

If you notice incorrect information but don't want to submit a PR, [open an issue](../../issues/new?template=update-provider.yml).

## YAML Schema

Every provider file must include these required fields:

```yaml
slug: provider-slug        # Unique identifier (lowercase, hyphens)
name: "Provider Name"      # Display name
description: "..."         # Brief description
website: https://...       # Main website
status: active             # active | beta | deprecated | unknown
category: first_party      # first_party | aggregator | marketplace | infrastructure | workflow | proxy | enterprise | self_hosted
models:                    # At least one model required
  - slug: model-slug
    name: "Model Name"
    type: text_to_image    # See full list of types below
    status: active
```

### Model Types

`text_to_image` | `image_to_image` | `text_to_video` | `image_to_video` | `inpainting` | `outpainting` | `upscaling` | `background_removal` | `style_transfer` | `face_swap` | `face_restore` | `3d_generation` | `video_editing` | `image_enhancement` | `colorization` | `vectorization` | `avatar_generation` | `lip_sync` | `multi_modal`

### Provider Categories

| Category | Description |
|----------|-------------|
| `first_party` | Creates their own models (OpenAI, Stability AI) |
| `aggregator` | Hosts models from multiple creators (Replicate, fal.ai) |
| `marketplace` | Community model sharing + generation (CivitAI) |
| `infrastructure` | GPU cloud / serverless endpoints (RunPod, Vast.ai) |
| `workflow` | Pipeline-based generation (ComfyDeploy, Glif) |
| `proxy` | Unofficial API access (GoAPI, PiAPI) |
| `enterprise` | Commercially licensed (Adobe Firefly, Shutterstock) |
| `self_hosted` | Open source, run yourself (ComfyUI, InvokeAI) |

## Validation

Before submitting, validate your YAML:

```bash
# Install dependencies
pip install -e ".[dev]"

# Validate all YAML files
python -m genapi_registry.sync.cli --validate-only
```

## Code of Conduct

- Be accurate: only submit verified information with sources
- Be respectful: this is a collaborative project
- Be thorough: include pricing, capabilities, and limitations
