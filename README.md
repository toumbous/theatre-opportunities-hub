# International Opportunities Hub

Independent pilot for discovering international mobility opportunities for university students, initially theatre and performing arts. No institutional affiliation is implied.

## Architecture

- Python collects candidate links from configurable public sources, respecting robots.txt and stopping on access errors.
- Optional OpenAI title-only relevance hints (not a verifier).
- Daily GitHub Actions collection produces a review artifact. Candidates are never automatically published.
- Human-approved data in `data/approved.json` is validated, deduplicated and filtered by deadline.
- GitHub Pages serves the Greek frontend and `opportunities.json`.

## Start

1. Settings → Pages → Build and deployment → Source: GitHub Actions.
2. Actions → Discover opportunities → Run workflow.
3. Download the `opportunities-review` artifact and inspect candidates.json and report.json. Sources may change their HTML, block access or yield no links; collectors require live validation. No source is assumed to permit scraping solely because its page is public; confirm terms before enabling production collection.
4. Verify original calls, including eligibility for Greek students, funding and deadline. Add verified entries to data/approved.json via a commit or pull request. Never publish illustrative entries.
5. The publish workflow tests, builds and deploys the approved feed. Check the Actions log.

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

## Optional AI

Set repository secret OPENAI_API_KEY and repository variable OPENAI_MODEL to a model available to your API account. Without both, collection is rule-based and incurs no model API charges. AI sees only public candidate titles, not secrets or private data; it does not certify facts. Limit 15 titles per run. API usage may incur charges.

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

This is an initial implementation, not a validated production scraper. Candidate extraction uses HTML links rather than full call text. The initial approved dataset is intentionally empty. Manual approval is required; collection artifacts do not accumulate across runs. Verify source terms, selectors, GitHub Pages deployment, and university CMS policies before institutional deployment.
