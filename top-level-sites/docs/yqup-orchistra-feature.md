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

## Production deployment

Verified live on 29 December 2026:

- `https://yqup.com/#orchistra`
- `https://www.yqup.com/#orchistra`
- Review: `https://github.com/yqup/agentic-first/pull/2`, merged to `main`.
- Source commit: `7351da441a0f6240c924bf6ceae140bfa0305193`.
- Feature commit: `c11814f0c732ea6c851faae2789b1835b0bb4719`.
- Release: `yqup-com-20261229T214713Z`.
- Archive SHA-256:
  `2746fa259fccdd07a2387969f22adb43d1d50e7c617fe96d81c2b9fb35605bcc`.
- Rollback release: `yqup-com-20261023T080928Z`.
- Rollback archive SHA-256:
  `262d9b6fef2b88048d7f28fbb4526b970510469729bad0db3348412a15fd5ec9`.

### JENZ evidence

The exact candidate and installed baseline archives passed a content lifecycle
rehearsal as the unprivileged `jenz-cursor` user on `srv1362489`. It checked
per-file hashes over HTTP, rejected a corrupt package, served the candidate,
restarted the fixture, detected an empty-release failure, rolled back to the
baseline and re-promoted the candidate. Synthetic state was preserved and the
fixture listener stopped at completion.

This was a content rehearsal using a temporary standard-library HTTP server,
not a new container or host-runtime qualification. The packaged Node server,
contact modules, pinned Compose configuration and Caddy fragment were confirmed
byte-identical to the installed baseline. No runtime, infrastructure or mail
configuration changed.

JENZ receipt:
`/home/jenz-cursor/yqup-content-rehearsal-20261229/yqup-com-20261229T214713Z-lifecycle/receipt.json`.

Rehearsal script SHA-256:
`614b21471cebeccfa46779a6f58ea22bea70d818adb66b06c809b881c92e770b`.

### ANI evidence

The same checksum-pinned archive was promoted through `yqup-com-deploy-ani`
using the existing app-specific identity on ROKY. The gate recreated only
`site-yqup_com`, passed loopback health/profile/Matomo/form-readiness checks,
confirmed no server-source exposure, validated/reloaded Caddy and passed HTTPS
edge health checks for apex and `www`.

- Current: `/srv/apps/yqup.com/releases/yqup-com-20261229T214713Z`.
- Installer receipt:
  `/srv/deploy-state/yqup.com/receipts/yqup-com-20261229T214713Z.yaml`.
- Gate receipt:
  `/srv/deploy-state/yqup.com/receipts/yqup-com-20261229T214713Z.gate.yaml`.
- Result: `pass` at `2026-12-29T21:50:35Z`.
- No DNS or secret changes; existing contact settings and stored messages remain
  in their existing shared locations.

### Public acceptance

Crawler-style requests returned `200` on both hosts for the homepage, health,
llms, agentic profile, Matomo config/loader, favicon, robots, sitemap, feed,
manifest, privacy page, social image and new Orchistra artwork.

The public HTML and new image hashes matched the released files exactly. The
Orchistra destination and campaign attributes were verified, Matomo remains
site ID `5`, and the public Matomo surface checker passed. Contact readiness
returned `200` with the expected form-token field; no token was recorded and no
form was submitted.

Live desktop and mobile visual checks confirmed the section, loaded artwork,
tracked destination and no horizontal overflow. The live browser console had
zero errors and warnings.

Receipt copies and the exact rehearsal script are in
`docs/receipts/yqup-com-20261229T214713Z/`. No email was sent by deployment QA.

YQUP uses its standalone deployment lane. Orchistra's website remains deployed
separately from its own repository.
