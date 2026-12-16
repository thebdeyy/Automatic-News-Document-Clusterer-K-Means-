# DocCluster design system

## Direction
Taken from the reference: neutral charcoal, quiet surfaces, a filled pill for the active page, one blue accent, soft geometric type. Saturated color is reserved for clusters, so a color always means a group of documents. The cluster map is the signature element.

## Logo
Three documents (points) joined to a shared centroid inside a blue disc. Files: `assets/logo.svg` (compact/sidebar), `assets/favicon.svg`, `assets/wordmark-on-dark.svg`, `assets/wordmark-on-light.svg`. The wordmark SVGs use live Figtree text; convert to outlines before using them outside the product.

## Color (tokens in css/design-system.css)
| Token | Value | Use |
|---|---|---|
| bg | #1A1A1B | page |
| surface | #222223 | panels |
| raised | #2B2B2D | active, hover |
| line | #343437 | dividers |
| text / muted | #F2F2F3 / #98989F | content / secondary |
| accent | #2563EB | primary action |
| accent-text | #7AA7FF | links, focus, selected tab |
| warn | #E5A93F | sample-data and not-built notices |
| c1 to c8 | categorical | clusters only; always paired with a number or name |

## Type
Figtree (local, OFL). Page title 24/700, section 17/650, body 14, table 13, caption 12, stat 30. Tabular figures.

## Space, shape, depth
Spacing 4, 8, 12, 16, 24, 32, 48. Radius 6 (tags), 10 (controls), 14 (panels). Panels are flat; only dialogs and toasts cast shadows.

## Icons
Lucide, 18px, stroke 1.75, inline SVG. Copies in `assets/icons/`.

## Interaction and access
140ms transitions on hover and state changes; reduced motion respected. Visible focus ring. One primary button per view. Destructive actions ask first.

## Responsive
Above 1180px: full layout. Below 1180: Explore wraps the reader. Below 1000: single column. Below 760: navigation becomes a drawer.

## Honesty rules
Unbuilt features carry a "Design preview with sample data" notice. Every data page has an empty state. Scores stay locked until labels are supplied.

## Notes for the Streamlit translation
- Native: navigation (st.navigation), forms, uploader, selects, slider, dialogs (st.dialog), dataframe.
- Plotly: cluster map, SSE chart.
- Needs adaptation: the slide-over document drawer (use st.dialog), per-row remove buttons (use row selection plus Remove), sidebar icon-only collapse (Streamlit only hides the sidebar), global top search.
