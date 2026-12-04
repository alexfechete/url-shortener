# Demo script: URL Shortener (Group G)

Target length: **around 10 minutes**. The focus is the **pipeline**, not the UI.

| Part | Time | Presenter |
| --- | --- | --- |
| 1. Intro and the service | 0–1 min | Victor |
| 2. Fresh clone and tests | 1–4 min | Oisin |
| 3. GitLab: MR, review and CI | 4–7 min | Alexandru |
| 4. Running the app with Compose | 7–10 min | Rory, Conor |
| 5. Who did what and questions | 10–12 min | Victor, then everyone |

---

## What we need to check before the demo

- [ ] Everything we want to show is merged into `main` (repository freeze)
- [ ] Pipeline on `main` is green
- [ ] `make test` on a fresh clone shows **31 passed**
- [ ] Demo database is empty (the committed `urls.db` has old test links that show up on the "All URLs" page)
- [ ] Docker Desktop is **open and running** on the demo laptop
- [ ] Ran `make build` once beforehand so images are cached (no slow downloads on the day)
- [ ] Nothing else is using port 5000
- [ ] An **empty folder** ready for the fresh clone
- [ ] Browser tabs open: the GitLab project, a merged MR with a review comment, its green pipeline
- [ ] Terminal font made large enough to read on the projector
- [ ] Backup recording of the full demo saved on the laptop

---

## Part 1: Intro and the service (0–1 min), presented by Victor

**Show:** the README on GitLab

**Say:**
- We're Group G: Rory (App), Alexandru (Tests/CI), Oisin (Automation), Conor (Containers), Victor (Docs/Demo)
- We built a URL shortener: paste a long URL, get a short code; visiting the code redirects and counts the hit
- Stack: Python + Flask, SQLite, pytest, Make, Docker Compose, GitLab CI
- Today we'll show the whole pipeline: clone, test, review, CI, and running it

---

## Part 2: Fresh clone and tests (1–4 min), presented by Oisin

**Show:** terminal, in an empty folder

**Do:**
```bash
git clone https://gitlab.computing.dcu.ie/dev-ops-project/dev-ops-project.git
cd dev-ops-project
make build
make test
```

**Say:**
- We clone fresh to prove it works on any machine, not just our own laptops
- `make build` builds the Docker image; `make test` runs pytest **inside** a container, so everyone gets the same result
- There are 31 tests in two files: `tests/test_app.py` (the web pages) and `tests/test_api.py` (the JSON API)
- Point out a few as they pass:
  - `test_create_short_url`: valid URL gives a short link
  - `test_create_invalid_url_returns_400`: bad URL is rejected with **400**
  - `test_unknown_code_returns_404`: unknown short code gives **404**
  - `test_redirect_works`: short code redirects to the original URL
  - `test_health_endpoint`: `/health` reports the app and database are OK
  - `test_stats_hit_count`: visits are counted in the stats

**Expected result:** `31 passed`

**Optional, if time:** show a test can fail. Change an expected status code in `tests/test_app.py`, run `make test` (fails), change it back.

---

## Part 3: GitLab: MR, review and CI (4–7 min), presented by Alexandru

**Show:** GitLab in the browser

**Do:**
1. Open **Code → Merge requests → Merged**
2. Open one merged MR (TBC: pick one with a real review comment)
3. Show the **Changes** tab (the diff), the **review comment / approval**, and the green **pipeline**
4. Click into the pipeline and open the job log to show the tests running
5. Show the **Repository graph** (feature branches merging into `main`)

**Say:**
- Every change goes on a feature branch, then a merge request, reviewed by another member
- The pipeline runs automatically on every MR and on `main`; we only merge when it's green
- `git log` shows commits from all five of us under our own names

---

## Part 4: Running the app with Compose (7–10 min), presented by Rory and Conor

**Show:** terminal + browser

**Do:**
```bash
make run
```
1. Open http://localhost:5000
2. Paste `https://www.dcu.ie` and click **Shorten me**; a short URL appears under the box
3. Click the short URL: it redirects to dcu.ie
4. Click it 2 more times
5. Create a second link with a **custom code**: paste `https://www.dcu.ie`, type `dcu` in the "Custom code" box, click **Shorten me**; the short URL ends in `/dcu`
6. Try an invalid URL like `notaurl`; shows the 400 error message
7. Open http://localhost:5000/abcdefgh (unknown code); shows 404
8. Click **All URLs** in the menu: lists every link with its **Hits** column; the first dcu.ie link shows `3`
9. Open http://localhost:5000/health; shows `{"database": "ok", "status": "ok"}`
10. Optional: open http://localhost:5000/api/stats; the JSON API returns the total links and total hits
11. Stop everything:
    ```bash
    make clean
    ```

**Say:**
- `make run` starts the app with Docker Compose in the background
- Short links are stored in SQLite, and each redirect increases the hit count
- The same features are also available as a JSON API under `/api` (shorten, resolve, list, update, delete, stats)
- **(Victor)** `/health` is what a monitoring tool or Docker would check to see if the service is up: 200 when the database is reachable, 503 when it isn't

---

## Part 5: Who did what and questions (10–12 min), presented by Victor, then everyone answers questions about their part

**Show:** the README's **Who did what** table

**Do:** each person says one sentence about their part, then answers the marker's question.

| Member | Be ready to explain |
| --- | --- |
| Rory | Flask routes, `services.py` and `db.py`, the JSON API, URL and custom code validation, hit counter |
| Alexandru | The test fixture (`conftest.py`), why tests can fail, `.gitlab-ci.yml` |
| Oisin | Each Makefile target, `docker-compose.yml` |
| Conor | Each line of the Dockerfile, `.dockerignore` |
| Victor | `/health` and why it returns 503, the README, the MR workflow |

---

## If something goes wrong

| Problem | What to do |
| --- | --- |
| Docker won't start / build is slow | Switch to the backup recording for that part |
| Port 5000 already in use | `make clean`, then `make run` again |
| No internet for `git clone` | Use the copy already cloned on the laptop and say so |
| A command fails live | Stay calm, explain what it should do, move to the recording |