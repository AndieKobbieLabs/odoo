# PWA-to-native capability parity matrix

Target counterpart is native Android. This matrix is a design/implementation contract, not a claim that all capabilities are already built.

| PWA capability/reference | Warehouse mode | Rider mode | Android counterpart | Server contract |
|---|---|---|---|---|
| Login/session | Sign-in and company context | Same | Credential Manager where suitable; secure token storage | Odoo authentication contract to be selected |
| App switcher/navbar | Warehouse task navigation | Rider route navigation | Navigation Compose | Server-provided capabilities |
| Kanban/list | Receipts, pickings, exceptions | Assigned deliveries/stops | LazyColumn/LazyGrid | Paginated authorised read model |
| Forms/details | Picking/package detail | Stop/delivery detail | Compose detail screens | Versioned DTOs |
| Search/filter/group | Dock, route, risk queues | Route, status, exceptions | SearchBar/filter chips | Server-side filters |
| ActionSwiper | Assign, stage, resolve | Start, attempt, complete | AnchoredDraggable/SwipeToDismissBox | Swipe initiates command; confirm destructive action |
| Pull-to-refresh | Refresh queues | Refresh route | PullToRefresh | Network refresh and sync status |
| Chatter | Internal notes/timeline | Delivery timeline | Native timeline | Server permission; provider events correlated |
| Offline banner | Queue/connectivity state | Same | Connectivity + persistent banner | Client queue is not server acceptance |
| Offline cache | Assigned work/reference data | Assigned route/stops | Room | Encrypt, TTL, purge on logout |
| Offline mutations | Scan/count/stage/note | Attempt/outcome/evidence metadata | Room outbox + WorkManager | Allowlisted idempotent commands only |
| Barcode scanning | Receive/locate/pick/pack | Parcel verification | CameraX + ML Kit or scanner SDK | Server resolves scanned identifier |
| Camera | Damage/exception evidence | POD photos | CameraX | Separate secure upload |
| Signature | Optional handover | Recipient signature if required | Native canvas + accessible alternative | Consent and retention policy |
| GPS/location | Optional depot/geofence | Arrival/pin | Android location APIs | Purpose, accuracy and retention controls |
| Maps | Dock/yard context | Stop navigation | Map intent/provider SDK | Provider selection required |
| Risk badges | Triage queue | Eligibility display | Semantic Compose component | Server authoritative; show freshness |
| Address correction | Review raw/suggested address | Confirm door/pin | Native form/map | Versioned address snapshot |
| Carrier-safe label | Review/print | View label | Native layout | Actual carrier limits, not universal assumptions |
| WhatsApp recovery | Monitor pending verification | Initiate permitted contact | Deep link/backend trigger | Selected WhatsApp Business provider |
| Push notifications | Assignment/exception | Route/recipient update | FCM | Notification is a hint, never authority |
| PWA branding | Company theme | Same | Compose theme tokens | Authenticated allowlisted theme config |
| Install/fullscreen | Not applicable | Not applicable | Native lifecycle/edge-to-edge | No service worker/install prompt |
| Responsive breakpoints | Tablet/phone layouts | Phone-first | WindowSizeClass | Device matrix |
| Browser permissions | Camera/location | Same | Android runtime permissions | Just-in-time purpose disclosure |
| Reload/process death | Restore work | Restore route | Lifecycle + Room | Preserve pending outbox |
| Errors/dialogs | Validation/exception | Attempt/upload error | Snackbar/dialog/bottom sheet | Structured error codes |
| Audit trail | Picking/assignment history | Attempt/delivery history | Native timeline | Server audit authoritative |
| White-label icon/name | Theme/name | Same | Runtime theme; launcher icon generally build-level | Do not promise per-tenant launcher icon dynamically |

## Acceptance for each mapped capability
Verify route coverage, visible hierarchy, interactions, validation, state transitions, permissions, loading/empty/error/offline states, server side effects, audit events, device behaviour and accessibility. Screenshot similarity alone is not parity.
