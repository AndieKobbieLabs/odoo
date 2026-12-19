# Odoo PWA to native port guide

## Purpose

The existing Odoo 20 web/PWA implementation is a source of proven behaviour and design reference. It is not embedded into the native application. The port process extracts and specifies what the native app must reproduce, then implements it with native Android components.

## What to extract

For each relevant Odoo screen or addon feature, record:

- source file paths and upstream/custom ownership;
- route/action identifier and required groups;
- layout hierarchy and responsive breakpoints;
- design tokens: colour, typography, spacing, elevation, radii and icons;
- components and their states;
- gestures and action semantics;
- validation rules and error messages;
- loading, empty, offline, retry and conflict states;
- ORM/RPC calls, payloads and server-side side effects;
- model fields read or changed;
- access rights and record rules;
- tests and fixtures;
- screenshots at representative viewport sizes.

## Port mapping

| Odoo web/PWA concept | Native equivalent |
|---|---|
| Owl component | Compose screen/component |
| XML template | Compose layout |
| SCSS/CSS tokens | Compose theme/design tokens |
| Router/action service | Navigation Compose routes |
| ActionSwiper | Compose swipe/gesture interaction |
| Kanban/list/form views | Purpose-designed native queues and detail screens |
| ORM/RPC calls | Typed repository/API client |
| IndexedDB/local web storage | Room |
| Service worker/background sync | WorkManager + app sync coordinator |
| Browser camera | CameraX |
| Browser notifications | FCM + Android notification manager |
| Web attachment upload | Native file/camera upload pipeline |
| Chatter | Native timeline and messaging view |

The table is a conceptual mapping. It does not imply that Odoo's JavaScript or Owl code can be directly compiled into Kotlin.

## Port workflow

1. Inventory Odoo routes, actions, views, models, assets and custom addon files.
2. Identify the operational subset needed by Warehouse and Rider.
3. Record UI anatomy, tokens, states and interactions.
4. Trace each user action to the backend call and resulting business state.
5. Define typed API contracts and offline semantics.
6. Build Compose components and screens.
7. Connect to a test Odoo database and synthetic shipment data.
8. Test route, interaction and workflow parity.
9. Test native-only behaviour on physical Android devices.
10. Record gaps and obtain explicit acceptance before declaring parity.

## AI-assisted generation context

When preparing a context archive for Google AI Studio or another coding agent, include only the relevant source files and documentation, not the entire Odoo repository. Include:

- this guide and the parity matrix;
- exact Owl/XML/SCSS source for the target screens;
- related JS services and model definitions;
- addon manifest and access/security files;
- API contracts and example payloads;
- screenshots and interaction recordings;
- test cases and expected state transitions.

The coding agent must be instructed to build a native Kotlin/Compose app, not a WebView/TWA, and must not invent backend fields or API endpoints. Validate all generated code in Gradle and on devices.
