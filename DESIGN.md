---
name: JerukDeteksi
description: A camera-led workbench for one real fruit and one auditable decision.
colors:
  forest: "#183f34"
  forest-light: "#264e42"
  paper: "#f7f8f3"
  white: "#fff"
  ink: "#26382f"
  muted: "#606c62"
  line: "#dee4d9"
  primary-hover: "#285b46"
  secondary-hover: "#f0f3e9"
  input-border: "#cbd5c2"
  nav-selected: "#dbe7c8"
  bin-highlight: "#edf4e5"
  category-green: "#74945a"
  category-yellow: "#b69c3e"
  category-orange: "#d68c43"
typography:
  display:
    fontFamily: "Manrope, 'Segoe UI', sans-serif"
    fontSize: "30px"
    fontWeight: 750
    lineHeight: 1.3
    letterSpacing: "-.035em"
  headline:
    fontFamily: "Manrope, 'Segoe UI', sans-serif"
    fontSize: "16px"
    fontWeight: 750
    lineHeight: 1.5
    letterSpacing: "-.015em"
  title:
    fontFamily: "Manrope, 'Segoe UI', sans-serif"
    fontSize: "14px"
    fontWeight: 750
    lineHeight: 1.6
  body:
    fontFamily: "Manrope, 'Segoe UI', sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "Manrope, 'Segoe UI', sans-serif"
    fontSize: "12px"
    lineHeight: 1.6
  result:
    fontFamily: "Manrope, 'Segoe UI', sans-serif"
    fontSize: "18px"
    fontWeight: 750
    lineHeight: 1.6
    letterSpacing: "-.03em"
  count:
    fontFamily: "Manrope, 'Segoe UI', sans-serif"
    fontSize: "24px"
    fontWeight: 600
    lineHeight: 1.6
rounded:
  panel: "14px"
  control: "7px"
  navigation: "9px"
  bin-group: "12px"
  tag: "5px"
spacing:
  small: "8px"
  medium: "12px"
  large: "16px"
  section: "20px"
  grid: "24px"
  desktop-gutter: "40px"
components:
  button-primary:
    backgroundColor: "{colors.forest}"
    textColor: "{colors.white}"
    rounded: "{rounded.control}"
    padding: "10px 15px"
  button-primary-hover:
    backgroundColor: "{colors.primary-hover}"
  button-secondary:
    backgroundColor: "{colors.white}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "10px 15px"
  button-secondary-hover:
    backgroundColor: "{colors.secondary-hover}"
  input:
    backgroundColor: "{colors.white}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "9px 11px"
  panel:
    backgroundColor: "{colors.white}"
    rounded: "{rounded.panel}"
  nav-selected:
    backgroundColor: "{colors.nav-selected}"
    textColor: "{colors.forest}"
    rounded: "{rounded.navigation}"
    padding: "12px"
---

# Design System: JerukDeteksi

## Overview

**Creative North Star: "Field-study workbench"**

Mode: Operate. Platform: web. The camera-led workbench centers one real fruit and one auditable decision. Forest navigation, paper surfaces, locally served Manrope and restrained density support the operator's task. This is an implementation decision under the user's instruction to execute the agreed product; no separate user-approved image comp or permanent aesthetic preference exists.

Conventional navigation and native controls remain familiar. Empty and untrained states are first-class product states. The signature is a brief highlight of the committed virtual bin, with reduced-motion support. No photographic or marketing claims are invented.

**Key Characteristics:**

- Camera and measurements lead the task.
- Named states accompany color and missing data remains explicit.
- Flat bordered surfaces and compact, readable controls.

### Direction contract

THESIS: A camera-led workbench for one real fruit and one auditable decision.

OWN-WORLD: Field-study reference material contributes the forest/paper/citrus palette, Manrope typography, restrained density and a brief highlight of the committed virtual bin. It does not replace conventional navigation or controls.

STORY: Pair the device; capture; observe; commit one record; remove the fruit; inspect history/cloud state. Collection mode supports adding actual examples without counting them as sorting results.

FIRST VIEWPORT: Persistent familiar navigation, page title and connection status, a prominent camera area, adjacent measurement result and model-readiness state. On mobile these stack in task order. Empty and untrained states are first-class product states, not placeholders containing invented values.

FORM: Standard buttons, form inputs, disclosure for calibration, native file picker, tables and pagination. Signature move: the chosen virtual bin briefly highlights after a real event commit, with reduced-motion support.

Concept seed recorded: `296db11f`, Operate. Grounded implementation direction: field-study reference material. No comp-first workflow preference was stored. Skill finish review is scoped to the shipped code-led interface and actual captures; no image-fidelity claim is made.

## Colors

### Primary

Forest anchors navigation and primary actions; forest-light supplies navigation hover. Primary-hover supplies the action hover state.

### Secondary

Category green, yellow and orange are narrow swatches beside named virtual bins. They are not text colors or a substitute for category labels.

### Neutral

Paper is the page ground; white is the panel and control surface. Ink and muted separate main text from supporting text. Line divides panels and rows. Pale selected-navigation and bin-highlight surfaces indicate selection and a committed event. Input-border and secondary-hover support native controls. Exact values live in the frontmatter.

**The Named State Rule.** State and category names accompany color.

## Typography

Display and body use locally served Manrope variable, OFL licensed, with Segoe UI and sans-serif fallbacks. The hierarchy is compact: display for page headings, headline/title for panels, body for prose, label for metadata and controls, result for the current class, and count for virtual-bin totals.

Display reduces to 26px at 900px and 25px at 700px; panel headlines reduce to 14px on mobile. Result headings become 19px on mobile. Counts use 21px at 900px and 23px at 700px. Other shipped supporting roles include 13px subtitles and navigation, 17px sidebar copy, 18px brand text, and 19px camera-empty headings. These are observed component adjustments, not a new universal scale.

**The Readable Metadata Rule.** Metadata and controls have a 12px minimum. Counts, measurements, local pairing codes and history cells use tabular numerals. Supporting prose is constrained to 65ch where the layout provides explanatory blocks.

## Layout

Desktop uses a fixed 218px forest sidebar, a 74px header and a main container capped at 1510px with 40px horizontal padding. The work area is a camera/result grid (1.6fr / 1fr, minimum result width 285px, gap 24px), followed by three virtual bins. The camera viewport is 4:3 and contains media without cropping.

At 1150px the sidebar becomes 190px and gutters 24px. At 900px navigation compacts to a 78px icon rail, heading size reduces and bins become rows. At 700px navigation becomes a sticky top row with visible short labels, main gutters become 17px, and work areas stack in task order. Forms retain two-column coordinate pairs; other content grids stack. The 1600px breakpoint increases main top padding. Check horizontal overflow at 390px and narrower Android sizes when expanding features.

Spacing primitives record recurring gaps and gutters; component-specific padding remains in source and snippets. The earlier 32px spacing entry had no source evidence and is not retained.

## Elevation & Depth

Surfaces use flat tonal layering and thin borders; the shipped stylesheet has no box shadows. Dark media backing and an overlaid caption distinguish the live camera plane. Focus uses a visible 3px warm-brown outline with a 4px offset, carried in the sidecar because the frontmatter schema has no focus-ring property.

## Shapes

Panels use the panel radius; controls use the smaller control radius. Navigation and viewport corners are slightly softer than controls. The virtual-bin group has its own rounded enclosure and internal dividers. Tags are compact rounded rectangles; state dots and result markers are circles.

## Components

Buttons are compact, named actions. Primary is forest/white, secondary is white with a line border, and text actions use a transparent background. Desktop minimum height is 42px; the mobile base becomes 44px, with camera controls explicitly at 43px. Disabled actions retain their label and use reduced opacity. Hover changes the surface; keyboard focus keeps the global outline.

Panels group a heading, content and relevant status with white fill, line border and no shadow. Inputs and selects use white fill, the input border, control radius and a 42px minimum height. Labels remain visible. Calibration uses native disclosure, click-point marking and a numeric-coordinate alternative for keyboard access.

Navigation uses native buttons with an active surface and `aria-current`; compact and mobile layouts preserve accessible names. A native button activates the hidden file input and retains visible focus. History is a horizontally scrollable native table with pagination; named cloud-status tags supplement row text.

Virtual bins pair category swatches, names and tabular counts. The destination briefly highlights only after event commit. Its background transition lasts 350ms; the highlight is removed after 2200ms. All transitions are suppressed when reduced motion is requested.

## Do's and Don'ts

### Do:

- **Do** keep state/category names alongside color.
- **Do** use tabular numerals for counts and measurements.
- **Do** keep focus visible and provide native keyboard controls for file selection and calibration.
- **Do** label virtual sorting as simulation.

### Don't:

- **Don't** introduce decorative charts or random sample measurements.
- **Don't** present missing model, calibration or RGB data as measured values.
- **Don't** treat this implementation direction as a user-approved comp.

Actual desktop/mobile captures live in `data/verification/`. Browser checks cover pairing, upload, honest missing-model state, navigation and overflow. They do not prove camera capture on a physical Android phone, model accuracy or real Blynk delivery. The finish review disposition applies to the scored interface fixes only.

Not canonized: the shipped single-letter YOLO marker is an incumbent glyph treatment, not a reusable icon rule. No implementation defects are repaired by this record.
