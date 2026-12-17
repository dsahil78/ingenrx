# INGENrx website

A responsive, 32-page static website built from the supplied publication copy, with a Vercel function for contact submissions. The design uses the official brand colors and an SVG exported from the supplied Illustrator logo. The original brand files remain unchanged.

## Local preview

Requires Node.js/npm and Python 3.9 or later. Run `npm ci` to install the Vercel function dependency, then `npm run dev` and visit http://localhost:4173. Starting the dev server builds and validates the site first.

## Editing

- Publication copy: `content/website-copy.txt`
- Client case studies: `content/case-studies.json`
- Page templates: `build.py`
- Homepage opening sections: `design.py`
- Styling: `assets/style.css`
- Redesigned header and opening sections: `assets/opening.css`
- Navigation and inquiry interactions: `assets/site.js`
- Logo: `assets/logo.svg`

Run `npm run build` after editing source files. This generates all pages, copies `assets/` into `dist/assets/`, and validates internal links, assets, anchors, headings, and image alt text. It works even when `dist/` does not exist. Edit source files outside `dist/`; changes made directly to generated output are overwritten on the next build. Run `npm run check` to validate an existing build independently.

## Contact configuration

The contact form posts to the Vercel function at `api/inquiry.mjs`. Google Apps Script records each submission in a private spreadsheet. Once that save is confirmed, the website responds and Vercel requests an email notification in the background using `waitUntil`. The notification goes to `contact@ingenrx.com` with the visitor's email as the reply-to address. The `Inquiries` tab shows a timestamp, contact details, message, and email status for each submission.

### Connect the private Google Sheet

1. Create a private Google Sheet from the Google account that should own the inquiries and send notifications.
2. Open Extensions → Apps Script. Copy `integrations/google-sheets.gs` into the editor, save, and run the `setup` function. Authorize access to the spreadsheet, MailApp, and the scheduled task. This creates the headers, records the spreadsheet ID, and installs a five-minute recovery task for pending email notifications.
3. Generate a random shared secret using `openssl rand -hex 32`. In Apps Script Project Settings, add the script property `INQUIRY_SHARED_SECRET` with that value.
4. Deploy the script as a web app, choosing to execute as the owner and allow access to anyone. The spreadsheet itself stays private. The script validates the shared secret before writing any data. Copy the deployment URL ending in `/exec`.
5. In the Vercel project, set `INQUIRY_SHEET_URL` to the deployment URL and `INQUIRY_SHARED_SECRET` to the same secret. Keep these server-side environment variables private. Redeploy the website.

The contact form offers a prefilled email draft when online submission is unavailable. Once connected, a submission is confirmed after its row is saved. Email delivery is recorded separately, so an email failure still leaves the inquiry in the sheet. Use `npx vercel dev` for local testing with the function. `npm run dev` serves the static frontend for preview.

For an existing linked spreadsheet, replace the script with the latest `integrations/google-sheets.gs`, save, and rerun `setup`. Use Deploy → Manage deployments → Edit → New version to update the existing web app. Its `/exec` URL and shared secret remain valid. Pending notifications are picked up by the recovery task if the immediate background request fails. If a notification is marked Failed, the stored inquiry is available for manual follow-up, and an interrupted Sending status can be reviewed in the sheet.

Setup references: [Google Apps Script web apps](https://developers.google.com/apps-script/guides/web), [script properties](https://developers.google.com/apps-script/guides/properties), and [Vercel environment variables](https://vercel.com/docs/environment-variables).

Set `bookingUrl` in `assets/config.js` to connect discovery-call buttons to an HTTPS scheduling page. With an empty setting, those buttons link to the contact page.

## Design and content

The supplied brand palette is purple #4328B7, navy #101535, orange #FF7900, and slate #8D99AE. Geometric artwork follows the brand presentation. Appinventiv informed the scale of typography, navigation hierarchy, and service-led page structure. The project pages describe INGENrx client work with client names omitted.

The homepage uses a full-width photographic hero with selectable slides for process improvement, digital products, and AI adoption. The photographs are illustrative stock imagery.

## Photography

Photographs are illustrative and served locally as WebP under the [Pexels license](https://www.pexels.com/license/). The project photos illustrate the type of work described.

| Asset | Source |
| --- | --- |
| hero-process | [Workshop at a whiteboard](https://www.pexels.com/photo/people-having-a-meeting-9301243/) |
| hero-digital-slide | [Developers reviewing code](https://www.pexels.com/photo/men-working-on-a-computer-7988742/) |
| hero-ai-slide | [Person using ChatGPT on a laptop](https://www.pexels.com/photo/man-using-chatgpt-16094046/) |
| hero-digital | [Pexels photo 8353833](https://www.pexels.com/photo/8353833/) |
| hero-ai | [Pexels photo 7653571](https://www.pexels.com/photo/7653571/) |
| stock-team | [Pexels photo 3184338](https://www.pexels.com/photo/3184338/) |
| stock-industries | [Pexels photo 7511751](https://www.pexels.com/photo/7511751/) |
| web-development | [Pexels photo 15555858](https://www.pexels.com/photo/a-desk-with-a-laptop-and-monitor-displaying-websites-15555858/) |
| mobile-app-development | [Pexels photo 3912958](https://www.pexels.com/photo/engineer-developing-app-3912958/) |
| product-management-development | [Pexels photo 6804091](https://www.pexels.com/photo/project-manager-planning-tasks-6804091/) |
| digital-marketing-seo | [Pexels photo 12969403](https://www.pexels.com/photo/close-up-shot-of-a-laptop-computer-12969403/) |
| ecommerce | [Pexels photo 7667442](https://www.pexels.com/photo/person-doing-online-shopping-7667442/) |
| process-mapping | [Pexels photo 15543046](https://www.pexels.com/photo/15543046/) |
| process-improvement | [Pexels photo 8485866](https://www.pexels.com/photo/8485866/) |
| infrastructure-optimization | [Pexels photo 5480781](https://www.pexels.com/photo/5480781/) |
| esg-reporting | [Pexels photo 26806048](https://www.pexels.com/photo/26806048/) |
| program-project-management | [Pexels photo 7495649](https://www.pexels.com/photo/7495649/) |
| life-sciences | [Pexels photo 4031416](https://www.pexels.com/photo/4031416/) |
| legal | [Pexels photo 6077447](https://www.pexels.com/photo/6077447/) |
| consumer-goods-retail | [Pexels photo 7289719](https://www.pexels.com/photo/7289719/) |
| government | [Pexels photo 15210251](https://www.pexels.com/photo/15210251/) |
| professional-services | [Pexels photo 7688339](https://www.pexels.com/photo/7688339/) |
| information-technology | [Pexels photo 4597280](https://www.pexels.com/photo/4597280/) |
| visa-application-tracking | [Pexels photo 7654450](https://www.pexels.com/photo/7654450/) |
| shopify-storefront | [Pexels photo 3735623](https://www.pexels.com/photo/3735623/) |
| sports-club-booking | [Pexels photo 28320723](https://www.pexels.com/photo/28320723/) |
| online-checkout | [Pexels photo 6994285](https://www.pexels.com/photo/6994285/) |
| customer-onboarding | [Pexels photo 6814360](https://www.pexels.com/photo/6814360/) |
| ai-request-intake | [Pexels photo 16094047](https://www.pexels.com/photo/16094047/) |

Typography uses Google Fonts with local system fallbacks.

## Deploy on Vercel

The build uses `https://ingenrx.com` for canonical links, link previews, and `sitemap.xml`. Set the optional build environment variable `SITE_URL` to override that HTTPS origin.

Import the website repository into Vercel. The checked-in `vercel.json` configures:

| Setting | Value |
| --- | --- |
| Framework preset | Other |
| Build command | `npm run build` |
| Output directory | `dist` |
| Install command | `npm ci` |

Use the folder containing `vercel.json` as the Vercel Root Directory. If the imported repository is this `ingenrx-site` folder, leave Root Directory at its default (`.`). If your repository contains the parent `IngenRX` folder, select `ingenrx-site` instead.

Vercel's build image includes Python for the static build. The contact form runs on a Node.js Vercel Function. All 32 page routes are exported as directories containing `index.html`. `trailingSlash: true` matches the site's links, so nested URLs such as `/services/digital-transformation/web-development/` can be loaded directly. The root `404.html` supplies the not-found page.

You can also deploy from this folder using the Vercel CLI:

```sh
npx vercel
```

Authenticate and select your Vercel account/project when prompted. This creates a preview deployment. When you are ready to publish to production:

```sh
npx vercel --prod
```

The static pages build without credentials. Set `INQUIRY_SHEET_URL` and `INQUIRY_SHARED_SECRET` in Vercel to enable form submission. The optional booking URL in `assets/config.js` is public browser configuration.

`.vercelignore` excludes generated output, local tooling, and `.openai` metadata from CLI source uploads. Vercel rebuilds the site from source and serves only `dist/`. Existing `.openai/hosting.json` is retained for the earlier private Sites deployment and is not needed by Vercel.

References: [Vercel build configuration](https://vercel.com/docs/builds/configure-a-build), [build image](https://vercel.com/docs/builds/build-image), and [static project configuration](https://vercel.com/docs/project-configuration/vercel-json).
