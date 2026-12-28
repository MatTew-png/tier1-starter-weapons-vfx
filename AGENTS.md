# Workspace Agent Rules — Blockbench & Minecraft Asset Studio

This workspace builds Minecraft 3D models, textures, and resource packs (Blockbench `.bbmodel`, Java `java_block` JSON, Python generators, and Blockbench MCP workflows).

## Core Standards (Mandatory)
1. **Visual & 3D Quality:** Follow [docs/MINECRAFT_STYLE_RULES.md](docs/MINECRAFT_STYLE_RULES.md) before generating or editing any geometry, UV map, or pixel texture.
   - **No Mixels:** Maintain uniform texel density across the entire asset (e.g., consistent `16x16` or `32x32` per block unit).
   - **No Z-Fighting:** Never leave coplanar overlapping faces; offset or apply `inflate`/`deflate`.
   - **Color & Shading:** Use hue-shifted 4-shade ramps (Highlight / Midtone / Shadow / Colored Outline) with top-left directional lighting. Avoid pillow shading, banding, jaggies, and soft brushes.
   - **Geometry Discipline:** Define silhouette with coarse cuboids; put fine detail in textures. Avoid stair-stepping or chaining rotated cubes to fake smooth curves.
2. **Commercial & Brand Compliance:** Follow [docs/USAGE_GUIDELINES_COMPLIANCE.md](docs/USAGE_GUIDELINES_COMPLIANCE.md) for any public/commercial pack, server asset, or README.
   - Always include the mandatory non-official Mojang/Microsoft disclaimer on public/distributed packages.
   - No pay-to-win server perks, no official Mojang logos/box-art, and no blockchain/NFT integrations.
3. **Asset Documentation:** Use [docs/FEATURE_DOC_TEMPLATE.md](docs/FEATURE_DOC_TEMPLATE.md) (based on `minecraft.wiki` `Style_guide/Features`) when documenting new custom items, weapons, mobs, or packs.

## Workflow Checkpoints
- **Before Modeling:** Confirm target format (`java_block` vs Bedrock/Entity/ModelEngine), texel density (`16x16` / `32x32`), and element budget.
- **Java Format Limits:** Respect `[-16, 32]` element bounds (unless explicitly bypassed) and single-axis rotations (`22.5°` / `45°` steps).
- **Before Export / Delivery:** Verify UV proportions, zero Z-fighting, proper display pivots (First-Person, Third-Person, GUI, Ground), and run any project build script to confirm clean output.
