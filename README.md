# Devinda Kulatunge | Engineering Portfolio

A custom Astro portfolio for robotics, embedded systems, and computer engineering. Black background, red accents, locally bundled fonts, a project gallery, and Markdown project pages.

The primary website address is `https://devinda.io`. The source is hosted in the `devindakulatunge.github.io` repository, and the site is published through GitHub Pages. Canonical and social sharing URLs use the custom domain.

## Run locally

Use Node.js 24 and npm.

```bash
npm ci
npm run dev
```

Open the local address printed by Astro. The `--ignore-lock` flag keeps the development server in the foreground when run by an editor or preview supervisor.

```bash
npm run build
npm run preview
```

## Where to edit

| Content                                             | File                                  |
| --------------------------------------------------- | ------------------------------------- |
| Name, engineering focus, email, links, and metadata | `src/data/profile.ts`                 |
| Project gallery, background, and experience         | `src/pages/index.astro`               |
| Colors, typography, spacing, and responsive layout  | `src/styles/global.css`               |
| Project summaries and writeups                      | `src/content/projects/*.md`           |
| Images and videos                                   | `public/images/` and `public/videos/` |
| Project page layout                                 | `src/pages/work/[id].astro`           |
| GitHub Pages publishing                             | `.github/workflows/deploy.yml`        |

The `roles` and `focus` arrays in `src/data/profile.ts` set the two lines beneath the name in the header.

The project grid fits up to three columns according to the available space, using a preferred minimum card width of `18.75rem` (300 pixels at the default font size). Cards fit narrower screens without horizontal overflow. Page gutters and gallery spacing scale fluidly, the header can grow with wrapped text, and short viewports release sticky navigation so enlarged content has room to scroll.

## Add a project

Create `src/content/projects/your-project.md`. Its filename becomes the URL, such as `/work/your-project/`.

```markdown
---
title: Your Project Name
shortTitle: A clear title for the gallery
description: One sentence explaining what the project does.
category: Robotics
status: In development
year: '2026'
order: 4
image: /images/your-project.jpg
imageAlt: A useful description of the image.
tags: [C++, Python]
role: Explain what you personally contributed.
contribution: A short version of your contribution for the project card.
progress: What has actually been built or tested, and what is still ongoing.
context: Personal project
---

## The problem

Explain the goal and the constraints.

## My contribution

Describe your work and the important decisions.

## Results

Include evidence and state the limits of what was tested.
```

Categories currently supported by the schema are `Robotics`, `Embedded systems`, `Computer architecture`, and `Signal processing`. Update `src/content.config.ts` to add a category. The homepage shows every project directly, without filters. Each card includes its stage and a short personal contribution; the project page adds a fuller contribution and progress summary before the project media.

Optional frontmatter fields:

- `imageIsSnapshot`: set to `true` for original project screenshots or plots. The card preserves the whole image, and the case-study banner links to the full-size original.
- `imageWidth` and `imageHeight`: original pixel dimensions for snapshot images.
- `repository`: a real repository URL, shown as a link on the project page.
- `video`: an MP4 or WebM path, used as a muted, looping gallery preview with the image as its poster.

Keep videos short and compressed. Use an image as the poster so the preview remains useful before the video loads.

## Publish to GitHub Pages

1. In the GitHub repository, open **Settings → Pages**.
2. Under **Build and deployment → Source**, select **GitHub Actions**.
3. Merge the portfolio source into `main`. The included workflow builds and publishes it. Pull requests run the build without publishing.
4. Open the deployment link from the completed workflow.

## Custom domain

1. Add `devinda.io` as the custom domain in **Settings → Pages**.
2. Follow GitHub's current DNS instructions at your domain provider: <https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site>.
3. Enable **Enforce HTTPS** after GitHub has issued the certificate.

The build defaults to `https://devinda.io` for canonical and social sharing URLs. A repository Actions variable named `SITE_URL` can override this address for another deployment.

## Analytics

GoatCounter is included through the shared layout and configured in `src/data/analytics.ts`.
The dashboard is [gatsbydev.goatcounter.com](https://gatsbydev.goatcounter.com/).
Set `goatCounterSite` to the public site code from the dashboard, for example `your-site` for
`https://your-site.goatcounter.com`. An empty code disables collection. No API key or password
belongs in this file. The script is included only in production builds; GoatCounter also
excludes localhost visits by default.

Page views are recorded automatically. The existing links also record these events:

| Event | Action |
| --- | --- |
| `resume-download` | Click on either resume link. |
| `github-click` | Click on a GitHub profile or website source link. |
| `project-repository-click` | Click on a project's repository button. |
| `email-click` | Click on an email link. |

Each event includes the originating page path. Repeat clicks are counted as separate events.
These are link clicks, not confirmation that a PDF was saved, a repository was read, or an
email was sent. Direct PDF opens do not execute the website tracker. Ad blockers may prevent
collection, while the links themselves continue to work normally.

Campaign links can include `utm_campaign` and `utm_source`, for example
`https://devinda.io/?utm_campaign=career_event&utm_source=qr`. Campaigns appear automatically
in the GoatCounter dashboard when someone visits with a tagged link.

## Content notes

The Tinkerer is the original pixel character in About me. The approved standing pose is bundled in `src/assets/tinkerer.webp`. Astro generates responsive WebP versions, and the layout places the character below the introduction on desktop and beside it on smaller screens.

The compact portrait in `src/assets/tinkerer-portrait.webp` provides the shared header image and browser icons. The waving portrait in `src/assets/tinkerer-wave.webp` appears in the shared footer. The SVG favicon, root ICO fallback, PNG icons, and Apple touch icon all use the character portrait.

The About section uses locally bundled organisation logos from their official sources:

- University of Oulu: the white symbol from the [university icon sprite](https://www.oulu.fi/themes/custom/nextgen/dist/icons.svg), following the [logo guidelines](https://www.oulu.fi/en/brand-guidelines/design-elements/logo).
- Synopsys: the white SVG from the [official logo pack](https://www.synopsys.com/content/dam/synopsys/company/about/legal/synopsys-logos/synopsys-logos.zip).
- University of Nottingham: the [official logo for dark backgrounds](https://www.nottingham.ac.uk/etc.clientlibs/uon/clientlibs/clientlib-v2/resources/images/UoN-Logo-Dark.svg).

These marks identify the organisations in the education and employment history. They remain the property of their respective owners.

The project writeups describe ongoing work and coursework. The robotics project includes an actual prototype screenshot and a recorded demonstration from the November updates. The other SVG project illustrations are architecture concepts, not photographs or measured waveform captures.

The initial profile uses the supplied university email. Update `src/data/profile.ts` if you prefer another public contact address. There is no inactive résumé button; add a link once you have supplied the PDF you want to share.

The layout takes inspiration from the project presentation of Conor Wood Hayes. The header pairs a small name with the engineering focus areas, and the homepage opens directly with the work. The full personal background and location appear below it. Content is visible without JavaScript; the navigation remains available while scrolling. The implementation and illustrations are original.
