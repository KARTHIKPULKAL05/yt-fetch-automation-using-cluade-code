# Apple Store Clone Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task‑by‑task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce a pixel‑perfect replica of the Apple India Store page (https://www.apple.com/in/store) using a Next.js + shadcn/ui + Tailwind v4 scaffold.

**Architecture:** The clone consists of a Next.js app with individual React components for each major section (hero carousel, product grid, footer, etc.). Design tokens (colors, fonts, spacing) are extracted into CSS variables and consumed via Tailwind config. Assets are downloaded locally. Tests are written with Jest + Testing Library. The final page assembles components in `src/app/page.tsx`.

**Tech Stack:** Next.js (React, TypeScript), shadcn/ui, Tailwind v4, Playwright (for asset extraction), Jest, Testing Library.

---

### Task 1: Set up isolated worktree & scaffold

**Files:**
- Create worktree at `.claude/worktrees/apple-store-clone` (handled by workflow).
- Modify: `package.json` (add scripts if missing).
- Create: `README.md` (brief).

- [ ] **Step 1: Create worktree** (sub‑agent will run `git worktree add .claude/worktrees/apple-store-clone` based on current HEAD).
- [ ] **Step 2: Initialise Next.js scaffold** (run `npx create-next-app@latest . --typescript --eslint` inside worktree, then install `shadcn/ui` and Tailwind v4).
- [ ] **Step 3: Verify build** (`npm run build` should succeed).
- [ ] **Step 4: Commit scaffold**.

### Task 2: Extract design tokens (colors, fonts, spacing) from live site

**Files:**
- Create: `src/styles/tokens.css`
- Modify: `tailwind.config.cjs`

- [ ] **Step 1: Write failing test** (`tests/styles/tokens.test.ts` ensuring CSS variables exist after build).
- [ ] **Step 2: Run test (should fail).**
- [ ] **Step 3: Use Playwright to capture computed styles** (script `scripts/extract-tokens.js`).
- [ ] **Step 4: Populate `tokens.css` with `:root { --color-primary: #...; --font-sans: ...; ... }`.
- [ ] **Step 5: Extend Tailwind config to reference CSS vars via `theme.extend.colors` and `theme.extend.fontFamily`.
- [ ] **Step 6: Run test (should pass).**
- [ ] **Step 7: Commit token files.

### Task 3: Download all static assets (images, SVGs, icons)

**Files:**
- Create: `scripts/download-assets.js`
- Create folder: `public/assets/`

- [ ] **Step 1: Write failing test** (`tests/assets/download.test.ts` checking that asset files exist after script).
- [ ] **Step 2: Run test (fail).
- [ ] **Step 3: Implement script using Playwright to iterate over `<img>` and `<svg>` elements, saving to `public/assets/`.
- [ ] **Step 4: Run script, verify files.
- [ ] **Step 5: Run test (pass).
- [ ] **Step 6: Commit assets script and downloaded assets list.

### Task 4: Implement Hero Carousel component

**Files:**
- Create: `src/components/HeroCarousel.tsx`
- Create: `tests/components/HeroCarousel.test.tsx`

- [ ] **Step 1: Write failing test** (render component, expect heading "iPhone 15 Pro" and CTA link).
- [ ] **Step 2: Run test (fail – component missing).
- [ ] **Step 3: Implement component** using `next/image`, Tailwind classes, and CTA button from shadcn/ui (`PrimaryButton`).
- [ ] **Step 4: Run test (pass).
- [ ] **Step 5: Commit component and test.

### Task 5: Implement Product Grid component

**Files:**
- Create: `src/components/ProductGrid.tsx`
- Create: `tests/components/ProductGrid.test.tsx`

- [ ] **Step 1: Write failing test** (grid renders a list of product cards with image, title, price).
- [ ] **Step 2: Run test (fail).
- [ ] **Step 3: Implement component** pulling product data from a static JSON file placed in `data/products.json` (generated from site scraping).
- [ ] **Step 4: Run test (pass).
- [ ] **Step 5: Commit.

### Task 6: Implement Site Footer component

**Files:**
- Create: `src/components/SiteFooter.tsx`
- Create: `tests/components/SiteFooter.test.tsx`

- [ ] **Step 1: Write failing test** (footer contains links "Contact", "Privacy", and displays current year).
- [ ] **Step 2: Run test (fail).
- [ ] **Step 3: Implement component** using shadcn/ui `Footer` layout and Tailwind utilities.
- [ ] **Step 4: Run test (pass).
- [ ] **Step 5: Commit.

### Task 7: Assemble page layout

**Files:**
- Modify: `src/app/page.tsx`
- Modify: `src/app/layout.tsx` (if needed for global styles).

- [ ] **Step 1: Write failing test** (`tests/page/page.test.tsx` asserting that `<HeroCarousel />`, `<ProductGrid />`, and `<SiteFooter />` are rendered.
- [ ] **Step 2: Run test (fail).
- [ ] **Step 3: Update `page.tsx` to import and render the three components in order.
- [ ] **Step 4: Run test (pass).
- [ ] **Step 5: Commit page assembly.

### Task 8: Add responsive breakpoints and mobile tweaks

**Files:**
- Modify component files to include responsive Tailwind classes (e.g., `md:` prefixes).
- Create: `tests/responsive/responsive.test.tsx` using `window.innerWidth` mock to verify layout changes.

- [ ] **Step 1: Write failing responsive test**.
- [ ] **Step 2: Run test (fail).
- [ ] **Step 3: Add responsive classes to components.
- [ ] **Step 4: Run test (pass).
- [ ] **Step 5: Commit responsive updates.

### Task 9: Write comprehensive tests for all components

**Files:**
- Ensure each component has unit tests (already added in earlier tasks).
- Add integration test `tests/integration/page.integration.test.tsx` rendering full page and checking visual hierarchy.

- [ ] **Step 1: Write failing integration test**.
- [ ] **Step 2: Run test (fail).
- [ ] **Step 3: Ensure components expose required props and render correctly; adjust if needed.
- [ ] **Step 4: Run test (pass).
- [ ] **Step 5: Commit all test files.

### Task 10: Visual QA – compare screenshots

**Files:**
- Create: `scripts/visual-qa.js` (uses Playwright to take screenshots of the built site and compare with reference screenshots captured earlier).
- Create: `docs/qa/desktop.png` and `docs/qa/mobile.png` as reference.

- [ ] **Step 1: Write failing test** (`tests/visual/visual.test.ts` expecting screenshots to match baseline.
- [ ] **Step 2: Run test (fail).
- [ ] **Step 3: Run `npm run build`, serve with `next start`, capture new screenshots via script.
- [ ] **Step 4: Compare diff; adjust components as needed.
- [ ] **Step 5: Run visual test (pass).
- [ ] **Step 6: Commit QA assets and scripts.

### Task 11: Final build, lint, and branch preparation

**Files:**
- No new files; just run commands.

- [ ] **Step 1: Run `npm run lint` (ensure no errors).
- [ ] **Step 2: Run `npm run build` (ensure production build succeeds).
- [ ] **Step 3: Ensure all tests pass (`npm test`).
- [ ] **Step 4: Push worktree branch to remote (`git push -u origin apple-store-clone`).
- [ ] **Step 5: Open PR via `gh pr create` with title "feat: Apple Store clone" and description summarising implemented sections.
- [ ] **Step 6: Mark plan complete.

---

**Execution Handoff**

Plan saved to `docs/superpowers/plans/2024-04-08-apple-store-clone.md`. Two execution options:

1. **Subagent‑Driven (recommended)** – I will dispatch a fresh subagent for each task, review spec compliance then code quality before moving on.
2. **Inline Execution** – Execute tasks sequentially in this session.

Which approach would you like to proceed with?