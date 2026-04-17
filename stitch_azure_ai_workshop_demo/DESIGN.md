# Design System Strategy: The Technical Curator

## 1. Overview & Creative North Star
This design system is built on the philosophy of **"The Technical Curator."** While many AI interfaces feel either overly clinical (standard SaaS) or chaotically "sci-fi," this system bridges the gap between deep technical capability and high-end educational clarity. 

The Creative North Star is **intentional transparency.** We break the traditional rigid grid by utilizing generous whitespace, layered surfaces, and "floating" terminal modules. Instead of a flat website, the interface should feel like a sophisticated physical workspace—an architect's desk where complex AI concepts are laid out on clean, premium paper. We use **asymmetry** in the layout (e.g., offset terminal outputs and right-aligned action bars) to guide the eye through the workshop flow, ensuring live presentations feel dynamic rather than static.

---

## 2. Colors: Tonal Architecture
To achieve a "Technical Curator" aesthetic, we move away from 1px black borders and embrace **depth through tonal shifts.**

### The "No-Line" Rule
Explicitly prohibit the use of `100%` opaque 1px solid borders for sectioning. Boundaries must be defined through background color shifts. For example, a module using `surface-container-low` should sit on a `surface` background to create a boundary without a line.

### Surface Hierarchy & Nesting
Treat the UI as a series of physical layers. 
- **Base Layer:** `surface` (#f8f9fa) for the main canvas.
- **Sectioning:** `surface-container-low` (#f3f4f5) for large layout blocks.
- **Interactive Elements:** `surface-container-lowest` (#ffffff) for primary input cards to provide a "raised" feel.
- **Terminal/Output:** `inverse_surface` (#2e3132) for high-contrast code blocks.

### The "Glass & Gradient" Rule
Floating panels and dropdowns must utilize **Glassmorphism.** Use `surface_container_lowest` at 80% opacity with a `backdrop-blur: 20px`. Main action buttons should use a subtle linear gradient from `primary` (#005faa) to `primary_container` (#0078d4) at a 135-degree angle to provide a "jewel" effect that feels tactile and premium.

---

## 3. Typography: The Editorial Voice
We utilize a dual-font approach to balance technical precision with modern accessibility.

*   **Headlines & Display:** `Inter` is our workhorse. We use `display-lg` and `headline-md` with tight tracking (-0.02em) to create an authoritative, editorial feel for workshop titles and module headers.
*   **Labels & Metadata:** `Space Grotesk` (via `label-md` and `label-sm`) provides a "monospace-lite" feel. This is used for technical tags, tokens, and AI status indicators, nodding to the "technical" nature of the workshop without being unreadable.
*   **Hierarchy for Live Demos:** Headlines must be high-contrast (`on_surface`) while secondary instructions use `on_surface_variant`. In a presentation setting, this ensures the "point of focus" is never lost.

---

## 4. Elevation & Depth: Tonal Layering
Traditional drop shadows are forbidden. We define hierarchy through the **Layering Principle.**

*   **Ambient Shadows:** If an element must float (e.g., a modal or floating action button), use an extra-diffused shadow: `box-shadow: 0 20px 40px rgba(0, 96, 171, 0.06)`. Note the 6% opacity tint using the `primary` color rather than grey, mimicking natural light refraction.
*   **The "Ghost Border" Fallback:** If a separator is required for accessibility, use the `outline_variant` token at 20% opacity. It should be felt, not seen.
*   **Layered Interaction:** When a user hovers over a card (moving from `surface-container-lowest` to `surface-container-high`), the transition should be a slow, 300ms ease, simulating the physical lifting of a sheet of paper.

---

## 5. Components: Technical Precision

### Buttons
*   **Primary:** Gradient of `primary` to `primary_container`. Border radius: `md` (0.375rem). No shadow, but a 1px `surface_tint` inner-glow.
*   **Secondary/Ghost:** `surface_container_lowest` with a "Ghost Border." On hover, shift background to `primary_fixed`.

### Terminal-Style Output Area
*   **Background:** `inverse_surface` (#2e3132).
*   **Typography:** `Space Grotesk` (14px).
*   **Detail:** Use a `tertiary_container` (#d34600) accent for "Processing" states and `primary_fixed` for "Success" logs. Forbid standard scrollbars; use a custom 4px pill in `outline_variant`.

### Cards & Lists
*   **Strict Rule:** No dividers. Separate list items using `1.5rem` of vertical whitespace or by alternating between `surface` and `surface-container-low`.
*   **Shape:** Use `lg` (0.5rem) for main workshop cards and `md` (0.375rem) for nested items to create a visual "shell" effect.

### Interactive Inputs
*   **Dropdowns:** Use the Glassmorphism rule. The selection highlight should be `primary_fixed` with `on_primary_fixed` text.
*   **Chips:** AI tags (e.g., "GPT-4") use `secondary_fixed` background with `on_secondary_fixed` text. The roundedness should be `full`.

---

## 6. Do's and Don'ts

### Do
*   **Do** use asymmetrical margins. If the main content is centered, let the technical metadata float in the right margin to create an editorial layout.
*   **Do** use the `tertiary` (#a93600) and `secondary` (#7448a9) colors sparingly as "spark" accents for AI-generated insights or highlights.
*   **Do** maximize contrast for code blocks. Use `inverse_on_surface` for text within terminal areas to ensure readability during live demos.

### Don't
*   **Don't** use 100% black (#000000). Use `on_surface` (#191c1d) for text to maintain a premium, softer look.
*   **Don't** use "Card Shadows" to separate sections. Use background color steps (e.g., `surface` vs `surface-container-low`).
*   **Don't** use standard "Blue" for every link. Use `primary` for actions and `on_surface_variant` for subtle navigation.