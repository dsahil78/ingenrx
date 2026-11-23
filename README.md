# INGENrx website

A responsive, dependency-free, 29-page static website built from the supplied publication copy. The design uses the official brand colors and an SVG exported from the supplied Illustrator logo. The original brand files remain unchanged.

## Local preview

Run `npm run dev`, then visit http://localhost:4173.

## Editing

- Publication copy: `content/website-copy.txt`
- Page templates: `build.py`
- Styling: `dist/assets/style.css`
- Navigation and inquiry interactions: `dist/assets/site.js`
- Logo: `dist/assets/logo.svg`

Run `npm run build` after editing copy or templates. Run `npm run check` to validate internal links, assets, anchors, headings, and image alt text.

## Contact configuration

Add your email address and/or HTTPS scheduling URL in `dist/assets/config.js`.

- `bookingUrl` connects discovery-call buttons to your scheduling service.
- `contactEmail` makes the inquiry form open the visitor's email app with a prepared message. It does not send automatically.
- Until these are supplied, visitors can prepare, copy, or download an inquiry. The site clearly states that it has not been sent.

A server-side form delivery integration can be added later if desired. Form drafts are not stored or transmitted by this website.

## Design and content

The supplied brand palette is purple #4328B7, navy #101535, orange #FF7900, and slate #8D99AE. Geometric artwork follows the brand presentation. Appinventiv informed the scale of typography, navigation hierarchy, and service-led page structure. Project examples are explicitly illustrative. No client results, endorsements, or testimonials were invented.

Workplace photograph: https://images.unsplash.com/photo-1497366754035-f200968a6e72 (served from a local downloaded asset). Typography uses Google Fonts with local system fallbacks.

## Deployment

The complete static site is in `dist/`. All routes are exported as directories containing `index.html`. `.openai/hosting.json` contains the Sites project identity and static deployment configuration.
