# CareerCards frontend (Next.js 15)

The Georgian/English student workspace uses **FastAPI** in `../backend` for accounts, profiles, feed, saved/history, inbox and all five-card operations. Browser requests use the same-origin `/service` reverse proxy, with credentials and mutation headers; Next.js does **not** connect to Neon directly. Keep frontend/API canonical origins consistent, including diagnostic ports, or CSRF checks correctly reject mutations.

Requires Node.js 20.9+. Start the Python API first using `../backend/README.md`.

```bash
cd app
cp .env.example .env.local
# Configure NEXT_PUBLIC_API_URL=http://127.0.0.1:8000 and the browser PostHog key.
npm ci
npm run dev
```

Open `http://localhost:3000/` for current opportunities, `/?view=profile` for the saved profile, `/?view=notifications` for automatic opt-in/frequency and the inbox, `/?view=account` for security/sign-out, `/?view=saved` for saved items, `/?view=cards` or `/?src=friend` for the anonymous five-card journey, `/privacy` for the current notice, or `/admin` for curator operations. The legacy `/?view=settings` resolves to profile. The curator enters the token privately into the password-style form; **do not put it in a URL**. Source drafts, corrections/approval, registry scans, job retry and sender connection/status sit behind this API-validated entry.

Georgian is the first-visit default. The visible language selector persists a one-year `cc_locale` cookie and a local-storage fallback; server rendering uses the cookie. Signed-in language changes also update the account locale for email. Interface labels, errors, settings, curator tools, privacy and five-card controls support both languages. Original source titles/facts and user-entered preferences retain their original language. The self-hosted Noto Sans Georgian font supports the whole UI; dates use Asia/Tbilisi, including a Georgian month fallback for browsers whose ICU omits Georgian.

After saving a profile, **Find matching opportunities** reuses it through the personal feed API. It has separate idle/loading/results/empty/failure states. Filters and sorting update the URL. **Manage notifications** is independent: explicitly enable future updates, select immediate-after-discovery or daily, choose channels and save. Saved indicators reflect server responses, not draft selections. Native checkbox/radio controls, full clickable choice areas, inline validation, unsaved-change protection and focus-managed dialogs communicate state. Automatic delivery needs a running worker and configured transport; missing configuration is shown honestly.

The modular shell is `StudentWorkspace.tsx`; profile, search, notification settings/inbox and authentication have dedicated components. `globals.css` owns semantic colors and responsive tokens; [DESIGN.md](../DESIGN.md) records the selected green direction. See [implementation and verification](../docs/ux-implementation.md) for changed contracts and operational requirements.

Register with email/password, optionally sign in/link Google, edit profile and explicitly select courses/hackathons. AI explanations are opt-in and do not replace deterministic hard constraints. Save/history/feedback belong to the authenticated account. Unknown eligibility/dates stay visible; original-link opening does not mean an application was submitted. Notifications require browser-independent worker configuration from the backend guide.

The only browser env names are `NEXT_PUBLIC_API_URL`, `NEXT_PUBLIC_POSTHOG_KEY`, `NEXT_PUBLIC_POSTHOG_HOST`, `NEXT_PUBLIC_POSTHOG_REGION` and environment flags. All Google API/OAuth secrets, SMTP credentials, database URL and encryption key are server-only. Next.js bakes public values and rewrite destinations into the build: rebuild after changing them. Prefer registering the same-origin Google callback `http://localhost:3000/service/api/account/google/callback`; see the backend guide for the already registered direct local callback and test-user restrictions. Interactive OAuth is not yet verified.

Verification:

```bash
npm test
npm run lint
npm run typecheck
npm run build
npm run test:e2e
```

Playwright requires Chromium (`npx playwright install chromium`), `TEST_PYTHON`, and a disposable loopback `TEST_DATABASE_URL` named `careercards_test*`. Build with `NEXT_PUBLIC_API_URL=http://127.0.0.1:55440`; fixtures own API 55440 and frontend 55441. On Windows use `npm.cmd` where script execution policy blocks `npm.ps1`. The four existing browser checks preserve publish/decide/complete/reload, prototype and outage assertions. Browser fixtures block analytics transport even if a local build includes the public key. See `docs/testing-handoff.md` for actual results and deeper checks still pending.

For Vercel or Railway, use repository root directory `app/`, set `APP_ENV=production`, `NEXT_PUBLIC_API_URL` to the hosted **HTTPS FastAPI origin**, plus `NEXT_PUBLIC_POSTHOG_KEY`, `NEXT_PUBLIC_POSTHOG_HOST=/ingest`, and matching region. The Lab 5 files in `app/prototype/` are what the build copies when `02-design/` is outside that root directory. Test the **deployed** URL on a phone with mobile data, not just `localhost`.
