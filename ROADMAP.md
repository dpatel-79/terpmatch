# TerpMatch Roadmap

## Part 1: Data collection (Python)
- [X] 1. Project scaffold: folder layout, requirements, .gitignore, README stub
- [X] 2. PlanetTerp API client: shared session, polite rate limiting, retries with backoff
- [X] 3. Pagination helper + fetch all courses -> `data/raw/courses.json`
- [X] 4. Fetch all professors with reviews -> `data/raw/professors.json`
- [X] 5. Fetch grade distributions per course, cached on disk so runs can resume
- [ ] 6. CLI entrypoint (`python -m pipeline.fetch_all`) with department filter + logging

## Part 2: Cleaning & scoring (Python)
- [ ] 7. Load raw JSON into pandas; dedupe, normalize professor/course names
- [ ] 8. Grade metrics per professor-course: avg GPA, % A-range, % W
- [ ] 9. Review metrics: avg rating, review count, recency weighting
- [ ] 10. Workload & teaching-clarity signals from review text
- [ ] 11. Normalize all metrics to 0-1 + shrink scores for professors with few reviews
- [ ] 12. Export compact `public/data.json` for the frontend + pipeline tests

## Part 3: Frontend (React / Vite / Tailwind)
- [ ] 13. Vite + React + Tailwind scaffold, load `data.json`
- [ ] 14. Course search bar with autocomplete
- [ ] 15. Ranked professor results list
- [ ] 16. Weight sliders with live re-ranking
- [ ] 17. Department filter + professor detail view

## Part 4: Ship
- [ ] 18. Deploy to GitHub Pages, README methodology section, screenshots