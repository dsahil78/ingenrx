# INGENrx website

A responsive, dependency-free, 29-page static website built from the supplied publication copy. The design uses the official brand colors and an SVG exported from the supplied Illustrator logo. The original brand files remain unchanged.

## Local preview

Requires Node.js/npm and Python 3.9 or later; no additional packages are needed. Run `npm run dev`, then visit http://localhost:4173. Starting the dev server builds and validates the site first.

## Editing

- Publication copy: `content/website-copy.txt`
- Page templates: `build.py`
- Homepage opening sections: `design.py`
- Styling: `assets/style.css`
- Redesigned header and opening sections: `assets/opening.css`
- Navigation and inquiry interactions: `assets/site.js`
- Logo: `assets/logo.svg`

Run `npm run build` after editing source files. This generates all pages, copies `assets/` into `dist/assets/`, and validates internal links, assets, anchors, headings, and image alt text. It works even when `dist/` does not exist. Edit source files outside `dist/`; changes made directly to generated output are overwritten on the next build. Run `npm run check` to validate an existing build independently.

## Contact configuration

Add your email address and/or HTTPS scheduling URL in `assets/config.js`, then rebuild.

- `bookingUrl` connects discovery-call buttons to your scheduling service.
- `contactEmail` makes the inquiry form open the visitor's email app with a prepared message. It does not send automatically.
- Until these are supplied, visitors can prepare, copy, or download an inquiry. The site clearly states that it has not been sent.

A server-side form delivery integration can be added later if desired. Form drafts are not stored or transmitted by this website.

## Design and content

The supplied brand palette is purple #4328B7, navy #101535, orange #FF7900, and slate #8D99AE. Geometric artwork follows the brand presentation. Appinventiv informed the scale of typography, navigation hierarchy, and service-led page structure. Project examples are explicitly illustrative. No client results, endorsements, or testimonials were invented.

The revised opening is inspired by https://dribbble.com/shots/27190003-Corporate-Website-Design-for-Digital-Transformation: floating navigation, a full-width photo hero, selectable service tabs, an editorial introduction, and layered service accordions. Breadcrumbs are omitted throughout the site. The photographs are illustrative stock imagery.

Hero photographs: generated editorial images for process improvement, digital product development, and human review of AI. The WebP files are served locally from `assets/hero-process.webp`, `assets/hero-digital.webp`, and `assets/hero-ai.webp`.

Workplace photograph: https://images.unsplash.com/photo-1497366754035-f200968a6e72 (served from a local downloaded asset). Typography uses Google Fonts with local system fallbacks.

## Deploy on Vercel

Import the website repository into Vercel. The checked-in `vercel.json` configures:

| Setting | Value |
| --- | --- |
| Framework preset | Other |
| Build command | `npm run build` |
| Output directory | `dist` |
| Install command | Empty; no dependencies to install |

Use the folder containing `vercel.json` as the Vercel Root Directory. If the imported repository is this `ingenrx-site` folder, leave Root Directory at its default (`.`). If your repository contains the parent `IngenRX` folder, select `ingenrx-site` instead.

Vercel's build image includes Python, used only during the static build. There are no runtime Python functions, server processes, or hosting-specific APIs. All 29 page routes are exported as directories containing `index.html`. `trailingSlash: true` matches the site's links, so nested URLs such as `/services/digital-transformation/web-development/` can be loaded directly. The root `404.html` supplies the not-found page; there is no catch-all homepage rewrite.

You can also deploy from this folder using the Vercel CLI:

```sh
npx vercel
```

Authenticate and select your Vercel account/project when prompted. This creates a preview deployment. When you are ready to publish to production:

```sh
npx vercel --prod
```

No environment variables are required. The contact form continues to prepare drafts until you supply the email or scheduling destination in `assets/config.js`. Configuration in that file is public browser configuration; do not add secrets there.

`.vercelignore` excludes generated output, local tooling, and `.openai` metadata from CLI source uploads. Vercel rebuilds the site from source and serves only `dist/`. Existing `.openai/hosting.json` is retained for the earlier private Sites deployment and is not needed by Vercel.

References: [Vercel build configuration](https://vercel.com/docs/builds/configure-a-build), [build image](https://vercel.com/docs/builds/build-image), and [static project configuration](https://vercel.com/docs/project-configuration/vercel-json).
