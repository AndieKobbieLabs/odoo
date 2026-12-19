# Original research audit

Source: Pasted text(20261219-150058).txt (1,588 lines). This audit separates upstream facts from AI-generated claims and target design.

## Findings retained
- Odoo's web client is an Owl application. The web addon contains the manifest/service-worker controller, client assets, navigation and offline-related code.
- Odoo's offline plugin uses browser storage and Odoo's RPC/ORM stack. It is not a native Android offline contract. Every queued operation must be independently tested for replay safety.
- Kanban, forms, chatter, navigation, responsive layouts, status badges and swipe interactions are source material for the native parity exercise.
- OCA/web is a separate addon ecosystem. A 19.0 addon must not be assumed compatible with Odoo 20.0.
- The product is one native Android application with Warehouse and Rider modes. No WebView/PWA wrapper is intended.
- Preserve the PWA in the repository as a reference and optional web workstation, not as the shipped mobile runtime.
- Risk Firewall is pre-dispatch address/carrier assessment. POD and failed-delivery outcomes feed address/door intelligence; POD is not the primary firewall.
- Recipients interact through WhatsApp and should not need to install the operations app.
- Both single-forwarder and multi-forwarder deployments are required; branding is not tenant isolation.

## Claims deliberately not accepted without verification
1. The transcript claims Odoo 20 removed ir.model.access and ir.rule and requires ir.access.csv. This is not accepted. Upstream Odoo 20 contains the base model/security implementation; verify exact access-control loading before choosing a format. Do not implement the proposed replacement CSV based on the transcript.
2. Issue IDs 310064, 295854, 296688 and 292772 are preserved as research leads only. Verify the issue content, affected branch, linked PR and merged commit before treating the described root cause as fact.
3. Do not assume a 2 GB offline cache, hard-refresh semantics or that stock picking actions are automatically safe to replay.
4. Do not assume JSON-2, action_submit_pod, web_search_read or other proposed RPC names are available custom contracts.
5. Do not infer tenant from request.env.company on a public request or trust an unvalidated Host header.
6. Do not auto-link OIDC users by email without provider trust and verified-email checks.
7. Do not store service-account JSON, HMAC keys or provider credentials in ordinary company fields or the mobile app.
8. The transcript's Google AI Studio GitHub-sync statement must be rechecked against current product documentation. Treat ZIP export/manual GitHub import as the conservative workflow.
9. The sample signing workflow requires review; signing keys must never enter source control or ordinary build artifacts.
10. Example Odoo colors, typography, spacing and swipe thresholds are hypotheses until extracted from the pinned source and compared with screenshots.

## Primary links
- Odoo 20: https://github.com/odoo/odoo/tree/20.0
- Web addon: https://github.com/odoo/odoo/tree/20.0/addons/web
- Manifest controller: https://github.com/odoo/odoo/blob/20.0/addons/web/controllers/webmanifest.py
- Offline plugin: https://github.com/odoo/odoo/blob/20.0/addons/web/static/src/core/offline/offline_plugin.js
- Web SCSS: https://github.com/odoo/odoo/tree/20.0/addons/web/static/src/scss
- Navbar: https://github.com/odoo/odoo/tree/20.0/addons/web/static/src/webclient/navbar
- Action swiper: https://github.com/odoo/odoo/tree/20.0/addons/web/static/src/core/action_swiper
- Stock: https://github.com/odoo/odoo/tree/20.0/addons/stock
- Mail: https://github.com/odoo/odoo/tree/20.0/addons/mail
- OAuth: https://github.com/odoo/odoo/tree/20.0/addons/auth_oauth
- Passkeys: https://github.com/odoo/odoo/tree/20.0/addons/auth_passkey
- OCA web: https://github.com/OCA/web
- OCA web 20.0: https://github.com/OCA/web/tree/20.0
- OCA PWA customization research lead: https://github.com/OCA/web/tree/19.0/web_pwa_customize

## Upstream files fetched during this work
Successfully fetched from Odoo 20.0: addons/stock/models/stock_picking.py, addons/stock/models/stock_move.py, addons/web/controllers/webmanifest.py, addons/web/__manifest__.py, addons/web/static/src/core/offline/offline_plugin.js, addons/web/controllers/database.py, addons/mail/models/mail_thread.py and odoo/addons/base/models/ir_model.py. Existence is verified; every behavioural claim is not.

Evidence labels used in this repository: Verified path, Research lead, Design proposal, Implemented, Not implemented.
