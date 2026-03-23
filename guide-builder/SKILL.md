---
name: guide-builder
description: Use when creating interactive single-page HTML technical guides, documentation pages, or educational content. Trigger on requests to build a guide, tutorial, reference page, or technical walkthrough.
---

# Guide Builder

Build self-contained, interactive single-page HTML guides with sidebar navigation and dark/light mode toggle.

## Two Modes

### Mode 1: Interactive (Topic-Driven)
User provides a topic. You ask questions one at a time to build out sections, then generate the full HTML.

1. Ask for the guide title and subtitle
2. Ask about the target audience and their existing knowledge
3. Ask about major topic areas / sections (propose a structure based on the topic)
4. For each section group, ask what key concepts, comparisons, or walkthroughs to include
5. Generate the complete HTML file

### Mode 2: Full Generation
User provides a topic + key points / outline. Generate the complete guide in one shot.

1. User provides: topic, audience, section outline, key points
2. Generate the complete HTML file directly

## Output Rules

- Output is always a **single self-contained HTML file** (no external dependencies except Google Fonts)
- File goes in the guides repository working directory
- Filename: `<topic-slug>-guide.html` (kebab-case)
- After creating the guide, update `README.md` to add the new guide to the table

## HTML Template Structure

Every guide MUST use the exact template in `template.html` in this skill directory. The template includes:

- Google Fonts: JetBrains Mono, Source Serif 4, DM Sans
- Full CSS with dark mode (default) and light mode variables
- Sidebar with brand, theme toggle, and nav groups
- Main content area with section-based navigation
- JavaScript for section switching and theme toggle with localStorage persistence

## Available Components

Use these CSS classes to build rich content within sections. All content goes inside `<div class="card">` blocks.

### Cards (primary content container)
```html
<div class="card">
  <h2>Card Title</h2>
  <p>Content paragraph.</p>
</div>
```

### Info Boxes (callouts)
```html
<div class="info">Default blue callout</div>
<div class="info green">Success / tip</div>
<div class="info orange">Warning</div>
<div class="info red">Danger / critical</div>
<div class="info purple">Note / reference</div>
<div class="info yellow">Caution</div>
```

### Tables
```html
<table class="tbl">
  <tr><th>Header 1</th><th>Header 2</th></tr>
  <tr><td>Cell</td><td>Cell</td></tr>
</table>
```

### Diagram Blocks (for protocol headers, packet formats, layered structures)
```html
<div class="pkt">
  <div class="pkt-c bg-ipv6" style="flex:1;"><div class="l">Label</div><div class="v">Value</div></div>
  <div class="pkt-c bg-seg" style="flex:2;"><div class="l">Label</div><div class="v">Value</div></div>
</div>
<div class="ann">Annotation text explaining the diagram</div>
```

Background classes for diagram cells: `bg-ipv6` (blue), `bg-srh` (purple), `bg-seg` (green), `bg-vpn` (teal), `bg-pay` (gray), `bg-mpls` (orange), `bg-tilfa` (orange-light), `bg-rem` (red dashed)

### Format Blocks (for address/ID structures with labeled parts)
```html
<div class="sid-fmt">
  <div class="sid-p bg-ipv6" style="flex:2;"><div class="n">Part Name</div><div class="val">Value</div><div class="bits">32 bits</div></div>
  <div class="sid-p bg-seg" style="flex:1;"><div class="n">Part Name</div><div class="val">Value</div><div class="bits">16 bits</div></div>
</div>
```

### Comparison Grids (side-by-side)
```html
<div class="cmp">
  <div class="cmp-c"><h4 style="color:var(--orange);">Option A</h4><p>Details</p></div>
  <div class="cmp-c"><h4 style="color:var(--cyan);">Option B</h4><p>Details</p></div>
</div>
```

### Step Blocks (numbered procedures)
```html
<div class="stp">
  <div class="stp-h"><div class="stp-n">1</div><div class="stp-t">Step Title</div></div>
  <p>Step description.</p>
</div>
```
Step number colors: default (blue), `.grn`, `.org`, `.red`, `.pur`

### Feature/Flavor Cards (3-column grid)
```html
<div class="flv-grid">
  <div class="flv"><div class="flv-name">Name</div><div class="flv-desc">Description</div></div>
  <div class="flv"><div class="flv-name">Name</div><div class="flv-desc">Description</div></div>
  <div class="flv"><div class="flv-name">Name</div><div class="flv-desc">Description</div></div>
</div>
```

### Tags (inline labels)
```html
<span class="tag t-r">Critical</span>
<span class="tag t-g">Supported</span>
<span class="tag t-o">Partial</span>
<span class="tag t-b">Info</span>
<span class="tag t-p">Advanced</span>
```

### Other Elements
```html
<div class="divider"></div>                    <!-- Horizontal rule -->
<div class="marker-ok">Success message</div>  <!-- Green dashed box -->
<div class="marker-bad">Error message</div>   <!-- Red dashed box -->
<div class="action">Action text</div>         <!-- Centered green text -->
<code>inline code</code>                       <!-- Inline code -->
```

## Sidebar Structure

Organize sections into nav-groups with labels:

```html
<div class="nav-group">
  <div class="nav-group-label">Group Name</div>
  <button class="nav-item" onclick="go('section-id')">Section Title</button>
  <button class="nav-item" onclick="go('section-id-2')">Another Section</button>
</div>
```

The first nav-item should have class `active`. The corresponding section div should also have class `active`.

## Content Section Structure

```html
<div id="section-id" class="section active">
  <div class="sec-title">Section Title</div>
  <p class="sec-sub">Brief subtitle or description</p>

  <div class="card">
    <h2>Topic</h2>
    <!-- content using components above -->
  </div>
</div>
```

## Quality Guidelines

- Each section should have 2-5 cards
- Use info boxes for key takeaways, warnings, and tips
- Use comparison grids when contrasting two approaches
- Use tables for structured reference data
- Use diagram blocks for protocol headers, packet formats, or layered architectures
- Use step blocks for procedures and workflows
- Keep card content focused — one concept per card
- Always use CSS variables (`var(--color)`) for inline style colors, never hardcoded colors
- Write for the stated audience — bridge from what they know to what's new
