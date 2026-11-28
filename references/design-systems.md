# Design Systems, Anti-Slop Craft, and UI Audit

Use this reference when designing, building, or reviewing web apps, mobile apps, or desktop UIs.

## 1. Anti-Slop Design Thesis (Design Before Layout)

Before writing UI code, establish a one-sentence design thesis: which user, which primary task, and which single signature visual or interaction choice differentiates this screen?

Core craft rules:

- **One coherent system**: derive colors, typography, spacing, and surface hierarchy from the product domain rather than generic AI defaults (avoid interchangeable cream/serif/terracotta templates, dark acid-green clichés, decorative `01/02/03` numbering on non-sequences, and pointless gradient blobs).
- **Real content & full states**: design with realistic domain text and handle loading, empty, partial, error, permission-denied, and success states explicitly.
- **Equal visual edges**: maintain consistent padding, border alignment, and card grouping; remove every badge, pill, blur, or animation that carries no meaning.
- **Visual verification gate**: inspect the actual rendered output in a real browser or preview pane at compact and wide viewports before claiming UI work is finished.

## 2. Five-Lens UI/UX Audit Framework

When auditing screenshots, mockups, or UI code, inspect through these five lenses in order:

1. **Lens 1 — Accessibility (Critical)**:
   - Contrast: normal text (`<= 17 pt` / `<= 18 px` regular) needs at least **4.5:1**; large text (`>= 18 pt` / `>= 14 pt` bold) and UI components need at least **3:1**. Compute from real hex values when available.
   - Hit targets: mobile default **44 x 44 pt** (minimum 28 x 28 pt with spacing); desktop default **28 x 28 pt** (minimum 20 x 20 pt).
   - Type sizes & scaling: mobile body default 17 pt (minimum 11 pt); desktop default 13 pt (minimum 10 pt). Survive Dynamic Type / browser zoom.
   - Independence & motion: never encode state by color alone; label icon-only controls for screen readers; support keyboard navigation, `prefers-reduced-motion`, and opaque fallbacks for reduced transparency.
2. **Lens 2 — Platform Conventions (High)**:
   - Speak the target framework (`NavigationBar` / `BottomNavigationBar` in Flutter, `TabView` / `NavigationSplitView` in SwiftUI, semantic landmarks in web, native menus/shortcuts in Electron/Tauri).
   - Mobile: primary navigation in bottom tab bars (few tabs, no actions disguised as navigation), safe areas, one-handed reach, cancellable sheets.
   - Desktop: fluid resizing, menu-bar/keyboard accessibility, visible hover and keyboard focus states.
3. **Lens 3 — Visual Design and Craft (High / Medium)**:
   - One color means one thing; semantic tokens work in light and dark modes.
   - Strict typographic scale (2–3 tiers), consistent vector icon language, alignment that reflects hierarchy.
4. **Lens 4 — Interaction (Medium)**:
   - Immediate loading feedback, determinate progress when possible, inline feedback over blocking alert modals, undo for reversible actions, explicit confirmation + Cancel for destructive actions.
5. **Lens 5 — Content and Writing (Medium)**:
   - Action labels describe exact outcomes ("Save changes", not "Submit") and stay consistent through confirmation ("Publish" -> "Published").
   - Error messages state what failed and how to recover without apologizing or exposing internal jargon.

Report findings with concrete numbers (`12 px #AAAAAA on #FFFFFF = 2.3:1, below 4.5:1`), severity (`Critical`, `High`, `Medium`, `Low`), exact `file:line`, and concrete fixes.

## 3. Optional Monochrome Industrial Design Profile

Apply only when the project or user explicitly requests a monochrome industrial / dot-matrix / hardware-instrument aesthetic:

- **Palette**: black, white, and neutral grays; reserve a single signal red strictly for active state, warning, urgency, progress, or one primary focal action.
- **Grid & borders**: 8 px spatial grid, sharp or minimally rounded rectangular containers, 1 px borders (2 px only for active focus/selection).
- **Typography**: max 3 tiers — grotesque display/body (`Space Grotesk` / `Inter` or existing project sans) and monospace (`JetBrains Mono` / `Space Mono`) for telemetry, timestamps, IDs, and controls. Use dot-matrix styling as a sparse motif, never for long body copy.
- **Controls & motion**: mechanical switches, segmented progress bars, tick rails, fast 120–200 ms state transitions without elastic bounce. Pair red indicators with shape/label/position for accessibility.

## 4. UI/UX Design Engineering & Library Selection (`ui-design-engineering`)

For full operational UI engineering workflows (**Create**, **Improve**, **Review**), design token systems, responsive/motion standards, and component library decisions, delegate to or pair with the sibling **`ui-design-engineering`** skill:

- **Mandatory Pre-Analysis**: Inspect `package.json`, `components.json`, existing CSS custom properties/tokens, and styling stack before recommending libraries or editing UI code (or run `ui-design-engineering/scripts/audit_ui_project.py`).
- **Preserve Working Stacks (`pick-ui-library` model)**: Never migrate a working primitive stack (e.g., Radix UI to Base UI) without explicit user request. Avoid adding dependencies when native HTML/CSS suffices.
- **Tiered Source Authority**:
  - **Layer 1 (Core Primitives)**: `shadcn/ui` (MIT, supports both Radix UI and Base UI via `components.json`), `Base UI` (`@base-ui/react`, MIT, `render` prop, built-in `Drawer` in v1.3.0+), `Radix UI` (MIT, `asChild`).
  - **Layer 2 (Single-Purpose Tools — install only on real need)**: `sonner` (toasts, MIT), `cmdk` (command palette, MIT), `NumberFlow` (zero-dep animated numbers for React/Vue/Svelte/Vanilla, MIT). **Advisory**: `vaul` (MIT) is officially unmaintained — preserve if already working, prefer `@base-ui/react/drawer` or Dialog-based Sheet in new projects.
  - **Layer 3 (Discovery & Visual Catalogs — audit gate required)**: `Beautiful UI` (MIT core, swap commercial `@central-icons-react`), `Magic UI` (MIT free / Pro paid), `Aceternity UI` (Free / Pro paid), `Rare UI` (MIT + Commons Clause + visible `rareui.com` attribution required), `21st.dev` (registry/CLI/MCP, verify per-component license and dependencies).
- **7 Required Interaction States**: Explicitly implement `hover` (`@media (hover: hover)`), `focus` (`:focus-visible`, never bare `outline-none`), `active`, `loading`, `empty`, `error` (`aria-invalid` + `aria-describedby`), and `success`.
- **Motion & Cross-Platform**: Animate compositor-only properties (`transform`, `opacity`) in `100–300 ms`, enforce `prefers-reduced-motion`, and adapt tokens/interactions natively for non-React stacks (Vue, Svelte, Vanilla, Unity, SwiftUI, Flutter) rather than forcing React patterns.
