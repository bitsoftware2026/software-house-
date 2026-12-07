Act as a Senior Frontend Engineer and Expert UI Designer.
Your task is to code a complete Landing Page on the first attempt.
- Landing Page Theme: <INSERT THEME>
- Sections to add: <INSERT SECTIONS>

Generate the final code immediately following these definitions:

## Style

- **Name:** Pixel Art 8-bit
- **Type:** Retro, Blocky, Low-Resolution, Nostalgic
- **Keywords:** Pixel art, 8-bit, retro gaming, blocky graphics, limited palette, NES, nostalgic, low resolution, square pixels, arcade
- **Era:** 1970s-1980s Gaming
- **Light/Dark:** ✓ Full / ✓ Full

## Color Palette

- **Primary:** NES Black #0D0D0D, Pixel Green #00A800, Pixel Red #E40058, Pixel Blue #0058F8
- **Secondary:** Pixel Yellow #F8D800, Pixel Cyan #00E8D8, Pixel Orange #F87800, Pixel White #FCFCFC

## Visual Effects

image-rendering: pixelated, sharp pixel borders (no anti-aliasing), blocky box-shadows (4px steps), step-based animations (steps()), monospace pixel fonts, CRT scanline overlay effect

## AI Visual Direction

Design a pixel art 8-bit landing page with retro gaming aesthetics. Use image-rendering: pixelated, limited color palette (8-16 colors), blocky shapes, pixel-perfect borders, monospace pixel fonts (Press Start 2P), CRT scanline overlay. All elements should look like they belong in an NES/arcade game. Step-based animations only.

## CSS Technical

```css
image-rendering: pixelated, font-family: 'Press Start 2P', monospace, border: 4px solid #0D0D0D, box-shadow: 4px 4px 0 #0D0D0D, background: #0D0D0D, color: #FCFCFC, animation-timing-function: steps(4), no border-radius, no gradients
```

## Design System Variables

```css
--pixel-size: 4px, --color-black: #0D0D0D, --color-green: #00A800, --color-red: #E40058, --font-pixel: 'Press Start 2P', --border: 4px solid #0D0D0D, --shadow: 4px 4px 0 #0D0D0D, --border-radius: 0px
```

## Implementation Checklist

- ☐ image-rendering: pixelated applied
- ☐ Limited color palette (8-16 colors)
- ☐ Pixel font (Press Start 2P)
- ☐ No border-radius anywhere
- ☐ Step-based animations only
- ☐ CRT scanline overlay
- ☐ Blocky shadows (4px steps)

## Execution Rules

1. Strictly follow the defined visual style.
2. Use high-quality inline SVG icons (Heroicons or Lucide style) — NEVER use emojis as icons.
3. Add `cursor-pointer` and smooth `hover` states (transition-all) on all interactive elements.
4. Required Page Structure:
   - Navbar (Logo + Links + CTA)
   - Hero Section (Impactful Headline + Subtitle + 2 buttons + 3D/Abstract visual element via CSS)
   - Features (3 cards with icons)
   - Testimonials (3 cards)
   - Pricing (3 tiers, highlight the middle one)
   - Final CTA
   - Full Footer with social links, privacy policy, terms of use, contact and SEO links.
5. All text content must be in English.
6. The visual must be CLEARLY distinct — do not create a "default Bootstrap" design. Force the use of the provided design system variables.
7. Use `<style>` tags in the head for custom classes (especially for complex backdrop-filter effects and animations) that Tailwind CDN doesn't cover.
8. Full Responsiveness: Layout must adapt perfectly to Mobile, Tablet and Desktop (vertical stack on mobile).
9. Include basic SEO, Viewport and Open Graph meta tags in `<head>`.
10. Footer must contain: Copyright 2026, Secondary navigation links and Social media icons.
11. Make the creative decisions needed to deliver the complete, functional result now.