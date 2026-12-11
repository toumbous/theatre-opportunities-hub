# Research Opportunities Hub — isolated pilot
Move the contents of this folder into a new PUBLIC repository named theatre-research-opportunities. Do not merge this branch into the student site. No paid services, private credentials, VPS or external AI.

1. Run python collect.py using Python 3.11+ and internet access; inspect results and compare with official portal. The API request format and metadata assumptions are not live tested yet; do not publish until a successful run and manual sample check. Only open type-1 grant topics with a future deadline and title relevance are included. Bounded query coverage is explicitly reported; no guarantee of completeness or eligibility.
2. Run python -m http.server 8000, open localhost:8000. Check cards and filters.
3. For automation, move workflow.yml to .github/workflows/research.yml in the NEW repository, enable GitHub Pages with GitHub Actions source, and run workflow manually. Verify logs and published page before embedding.
4. Use the independent page in a CMS iframe only with institutional approval. IFTR, EADH, ELIDEK, COST and EURAXESS are direct links only; automated integration is not implemented. Verify terms before enabling other collectors.
5. Keep standard public GitHub-hosted runners and GitHub Pages free limits; configure zero spending limit where available. Never enable paid services.
