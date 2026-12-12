# International Opportunities Hub

Independent pilot for discovering international mobility opportunities for university students, initially theatre and performing arts. No institutional affiliation is implied.

## Architecture

- Python collects candidate links from configurable public sources, respecting robots.txt and stopping on access errors.
- Student-first accessibility, funding and subject relevance ranking and bounded detail-page extraction; no paid AI or external API calls.
- Daily GitHub Actions collection produces a review artifact. A strict shortlist of fresh links from SALTO, On the Move, Hellenic Youth Participation and the European Youth Portal is automatically published in a separate discovery feed, clearly labeled unverified. Only manually approved records enter opportunities.json.
- Human-approved data in `data/approved.json` is validated, deduplicated and filtered by deadline.
- GitHub Pages serves the Greek frontend and `opportunities.json`.

## Start

1. Settings → Pages → Build and deployment → Source: GitHub Actions.
2. Actions → Discover opportunities → Run workflow.
3. Download the `opportunities-review` artifact and open index.html for a ranked review, or inspect candidates.json and report.json. Sources may change their HTML, block access or yield no links; collectors require live validation. No source is assumed to permit scraping solely because its page is public; confirm terms before enabling production collection.
4. Verify original calls, including eligibility for Greek students, funding and deadline. Add verified entries to data/approved.json via a commit or pull request. Never publish illustrative entries.
5. The publish workflow tests, builds and deploys the approved feed plus the separate discovery shortlist, triggered after successful collection. Check the Actions log. If no valid artifact is available, the shortlist is empty.

## Approved record example (fictional; do not publish)

```json
{
  "title": "Example workshop",
  "url": "https://example.org/call",
  "source": "Example organizer",
  "country": "France",
  "category": "workshop",
  "funding": "unknown",
  "eligibility": "Verified conditions for students",
  "summary": "Greek summary verified against source",
  "deadline": "2027-01-01",
  "verified_on": "2026-12-11"
}
```

Categories: workshop, festival, volunteering, summer-school, conference, exchange, residency, other.
Funding: full, partial, none, unknown. Use ISO dates. Do not claim full coverage without evidence.

## Zero-cost requirement

No paid APIs, API keys, subscriptions, VPS or premium runners. Use only standard GitHub-hosted runners in this public repository and GitHub Pages within free service limits. Review artifacts expire after 7 days. Set a zero spending budget with stop-usage enabled where supported in GitHub billing settings; do not enable paid features. If free limits or terms change, stop rather than incur costs.

## Local development

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python hub.py collect
python hub.py build
python -m http.server 8000 --directory build
```

Open http://localhost:8000. See docs/CMS.md for CMS integration.

## Limitations

This is an initial implementation, not a validated production scraper. Discovery extracts links; detail extraction checks a bounded, source-specific number of candidates per run, prioritizing youth sources and rotating the remainder. Deadline, funding, eligibility and location are unverified hints, not confirmed facts. Conflicting deadlines remain ambiguous. The review report remains an artifact; discovery.json contains only selected links and explicitly tentative deadlines. Entries expire after two days without a fresh check and are never promoted to verified records by a score alone. The approved dataset contains source-checked calls with explicit audience tags. The default frontend audience is undergraduate. Automated scores and audience tags remain hints, not proof of eligibility. Organisation-only calls, including OID requirements, are excluded from the student shortlist. CIVIS Agora and Eurodesk use separate public catalogue collectors; source availability is reported independently. Manual approval is required; collection artifacts do not accumulate across runs. Verify source terms, selectors, GitHub Pages deployment, and university CMS policies before institutional deployment.

## Broad student mobility (v0.7)
Topic tags cover theatre, dance, education, cultural management, heritage, film, digital arts, writing, social action and general mobility. Topic is a ranking signal, not a mandatory publication gate. Greek HYP calls preserve Opportunity_id and use labelled age, location, programme and deadline fields. Funding and eligibility are still tentative for automatic discoveries. No paid services.

## Additional collectors
CIVIS student calls are monitored through official NKUA announcements, with an explicit future deadline; past BIP cycles are not republished. ForesTEEN open-call links are checked individually. ESC and Eurodesk have bounded browser rendering when public HTML lacks links. Browser collection only follows exposed public links; no private API or access challenge bypass. If a catalogue has no stable exposed links, the report records the failure rather than inventing records. Chromium runs on standard free GitHub-hosted runners.

## Collector diagnostics
CIVIS Agora offering IDs and Eurodesk language-prefixed programme IDs are extracted from public links. Each source reports candidate, detail-read and public-shortlist counts. Alternative listings are attempted even if the primary listing is empty. Culture Moves Europe is monitored for review, not automatically treated as an undergraduate opportunity. No login, private API or access challenge bypass.

## Greek source expansion
U.Grow, Imagine Heritage and CET Platform Hellas are candidate sources with strict youth, national eligibility, international travel and deadline checks. Onassis, SNF, Ministry of Education, IKY, INEDIVIM and Culture for Change are review-only; a public article or a grant to an organisation is not an individual mobility call. PDF-only terms require human review. Parliament is not enabled as a collector until a relevant stable call listing is identified. Robots policies are cached per origin per run. Exact matching titles and deadlines are deduplicated; translated or differently named duplicates may still need review.

## Source resilience and international expansion
Pages merges up to three prior successful review artifacts with the latest run. Existing 48-hour freshness and deadline gates still apply; definitive fresh reads and 403/404/410 or robots denial suppress old observations. Retained links carry original timestamps, never a fabricated refresh. Public same-origin RSS/Atom feeds are used only if advertised by an accessible listing and robots permits. No 403, CAPTCHA or robots bypass. You in Europe joins the unverified youth feed; DUTH, diplomatic, cultural institute and theatre sources are review-only. A direct listing is never represented as a verified individual opportunity. The Pages build logs PUBLIC_FEED counts for the deployed artifact. Some new listing URLs and selectors still require live validation. No paid services.

## Source audit: 2026-12-12
Swipe Europe is a new public secondary source, not a guarantee of official eligibility. The collector reads Greece-filtered pages and checks each detail's exact eligible countries, physical location, age range, programme type and absolute deadline. Account-only application forms are not accessed. University of Thrace republications provide an independent public route for U.Grow, You in Europe and other sending organisations. Ministry Joomla article query strings retain stable identity. SALTO content uses additional legacy container selectors. SNF does not directly grant individual scholarships; track grantee calls rather than publishing grants to organisations. Blocked sites remain blocked. Fresh results are not invented. Source-specific status and counts appear in review/report.json.

## Source reconciliation
Secondary calls use explicit article links or curated same-project associations in config/crosscheck.json. Up to 12 public HTML originals are read per collection, subject to robots policy, HTTPS, path allowlist and time/size limits; no search API or access bypass. Closed or conflicting deadlines hold the secondary row for review. Matching dates are not eligibility verification. When the original is inaccessible, the secondary call remains explicitly unverified. Exact normalized titles with identical dates prefer primary sources; explicitly linked published originals suppress duplicate republications. Shared ESC project codes alone do not identify a vacancy. Greek Eurodesk's public announcements are review-only. Crosscheck evidence is stored in the review artifact; the UI exposes agreement or uncertainty.
