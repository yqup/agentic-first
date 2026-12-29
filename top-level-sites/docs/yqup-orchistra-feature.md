# YQUP Orchistra Feature

Date: 2026-12-29

## Page change

Added a dedicated `#orchistra` section to the YQUP homepage, before the connected
body of work. The section introduces Orchistra in language for leaders: agents
handing work over, visible progress and decisions returning to people.

The section uses the current Orchistra countryside illustration, served locally
at `/assets/yqup/orchistra-agent-work.webp`. Source artwork:
`https://www.orchistra.com/assets/orchistra/shepherd/hero-shepherd-orchistra.webp`.
It carries the existing YQUP product identity and ownership.

The feature has an `Explore Orchistra` link and a secondary route to the existing
Tony conversation section. The desktop navigation includes the new section.

## Source and analytics

- Content and asset mapping: `top-level-sites/sites.json`, `orchistra_feature`.
- Page styling and insertion point: `top-level-sites/pages/yqup/index.html`.
- Rendering: `yqupOrchistraSectionFor` in `top-level-sites/build-sites.mjs`.
- Generated homepage: `top-level-sites/dist/yqup.com/www/index.html`.
- Destination: `https://www.orchistra.com/`.
- Campaign: `yqup_to_orchistra`.
- Source / medium: `yqup.com` / `owned-referral`.
- Content: `orchistra_feature_explore`.
- Funnel action: `source_to_orchistra`.
- Matomo site ID remains `5`.

The existing Orchistra ecosystem link uses the same `www` destination and keeps
its separate placement attribution. No pricing, launch-time or integration
claims are introduced.

## Verification

- Generator syntax and full nine-site build passed.
- Existing social-preview and public-discovery checks passed for all nine sites.
- Generated YQUP runtime syntax passed.
- Checked the feature, local image, exact destination, campaign parameters,
  funnel attributes and Matomo site ID in generated HTML/configuration.
- Playwright checks passed at widths `1440`, `1101`, `900`, `390` and `320`:
  no horizontal or CTA overflow, and the image decoded successfully.
- Desktop and mobile screenshots saved under ignored `output/playwright/`.
- The static preview lacks `/api/contact/token`; its expected 404 is from the
  existing booking form, unrelated to this content change. No form was submitted.
- `git diff --check` passed.

Unrelated PNG differences from the full build were restored from this clean
worktree's baseline and are excluded from the change.

## Release status

Prepared and verified locally. No production deployment is claimed by this note.
YQUP has a standalone deployment lane; use `deploy/yqup-com/README.md` for release
preparation and the app-scoped gate. Orchistra's website is deployed separately
from its own repository and is not changed by this YQUP feature.

Local preview: `http://127.0.0.1:8411/#orchistra`.
