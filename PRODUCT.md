# CareerCards product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Georgian university students, initially in Kutaisi, looking for relevant entry-level jobs, internships and explicitly selected learning opportunities. The primary scene is a student checking opportunities on a phone and returning to saved preferences rather than filling in the same profile again.

## Product Purpose

Help students understand eligibility and choose their next career action from source-backed opportunities. A saved profile supports finding current matches; a separate opt-in configures future matching notifications. Opening the original listing does not mean an application was submitted.

## Operating Context

Next.js/React frontend, FastAPI application backend and PostgreSQL. Existing anonymous five-card course journey, curator review, source provenance, saved items/history, accounts and analytics remain supported. Course evidence and human observations must not be fabricated.

## Capabilities and Constraints

Backend phase (17 December 2026): optional private PDF/DOCX CV, persistent original
Georgian/English career preferences (including alternative professions), immediate
catalog search, versioned recommendations, source-quoted general summaries, richer
rejection reasons and independent automatic delivery settings are API capabilities.
New features await frontend wiring. Explicit preferences override CV/inferred hints;
unknown, any and excluded conditions are distinct. CV/AI/alerts remain optional.
Central discovery defaults to two hours; daily email delivery uses a saved local
time/timezone. An operating worker and configured external AI/email are deployment
dependencies. See [API contract](docs/API_CONTRACT.md) and
[implementation report](docs/IMPLEMENTATION_REPORT.md). No academic gate is newly claimed.

- Preserve all existing profile attributes, authentication/session ownership, public API contracts and source integrations unless a concrete correction is necessary.
- Keep manual recommendations separate from future notification preferences. Results reflect available collected opportunities, with distinct processing, empty and failure states.
- Support notification opt-in, immediate-after-discovery and daily frequency, quiet hours, saved settings and disable controls. Delivery depends on a configured background worker and transport; never imply unverified future delivery.
- Preserve jobs/internships and explicitly selected courses/hackathons, without requiring AI consent for deterministic matching.
- English and Georgian cover the whole interface. The owner confirmed Georgian on first visit and persistence of the user's later language choice on 16 December 2026.
- No paid services, unnecessary dependencies, production deployment changes, tag changes, fabricated opportunities or new personal research records.

## Brand Commitments

Keep the CareerCards name, natural Georgian and the existing Calm Green visual system. The owner's refinement request prioritizes fewer competing actions, familiar account navigation, a coherent profile/CV save and persistent vacancy-action semantics. Preserve successful tag, language, location and salary inputs; avoid gradients, decorative badges, excessive cards and meaningless animation.

## Evidence on Hand

Existing implementation in app/ and backend/, course/reference documents, deployed product URLs and historical test records. Actual current behavior must be inspected locally before making new verification claims. New user research and guaranteed notification uptime are not supplied facts.

## Product Principles

1. Make current account, selection and saved state explicit.
2. Reuse saved information; separate finding now from receiving later.
3. Preserve provenance and uncertainty; failure is never an empty successful result.
4. Use accessible native controls and clear feedback across languages and screen sizes.
5. Preserve working product and course contracts while fixing specific defects.

## Accessibility & Inclusion

Keyboard operation, visible unobscured focus, labeled inputs, clear selected states beyond color, announced async results, readable contrast, reduced motion and layouts that reflow on small phones in both languages.
