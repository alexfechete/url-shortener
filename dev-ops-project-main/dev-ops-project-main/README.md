# Dev-Ops Project: URL Shortener

A small web service that turns long URLs into short codes, redirects visitors
who use a short code, and keeps track of how often each link is used.

## Team and roles

| Name | Student ID | Email | Role |
| --- | --- | --- | --- |
|  | | | Automation |
|  | | | App |
| Alexandru Fechete | | | Tests-CI |
| | | | Containers |
|  |  | | Docs/demo |

## MVP (minimum viable product)

We chose the URL shortener out of our original ideas (notes app, weather app,
reminder app) because it has clear behaviours that are easy to test and demo.

### Behaviours

| # | Behaviour | Expected result | Status |
| --- | --- | --- | --- |
| 1 | Create a short link | Submitting a valid URL returns a short code | Done |
| 2 | Resolve a short link | `GET /<code>` redirects to the original URL | Done |
| 3 | Unknown code | `GET /<code>` with a code that does not exist returns **404** | Done |
| 4 | Reject bad input | Submitting an empty or invalid URL returns **400** | Done |
| 5 | Hit counter | Each redirect increases that link's hit count | Done |
| 6 | List links | The **All URLs** page (`/urls`) and `GET /api/urls` list codes, URLs and hit counts | Done |
| 7 | Health check | `GET /health` confirms the app and database are working | Done |
| 8 | Custom codes | A link can be given its own code (letters/numbers, max 32 chars, not a reserved word like `api` or `health`) | Done |
| 9 | Manage links | Links can be updated or deleted from the All URLs page or the JSON API | Done |
| 10 | JSON API | All features are also available as JSON under `/api`, plus `/api/stats` for totals | Done |

Data is stored in a SQLite database file.

### Tech stack

- **App:** Python, Flask
- **Database:** SQLite
- **Tests:** pytest
- **Automation:** Make (`make build`, `make test`, `make run`, `make clean`)
- **Containers:** Docker and Docker Compose
- **CI:** GitLab CI/CD

### Feature ownership

| Area | Owner |
| --- | --- |
| App routes (create, resolve, list, hits) | Rory |
| Tests and `.gitlab-ci.yml` | Alexandru |
| Makefile and Docker Compose | Oisin |
| Dockerfile | Conor |
| README, demo script, `/health` | Victor |

## Workflow

- Every change is made on a feature branch (for example `feature/containers`).
- Changes reach `main` only through a merge request reviewed by another member.
- A merge request is merged only when the CI pipeline is green.

## How to build, test and run

### Prerequisites

- [Git](https://git-scm.com/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (includes Docker Compose), running
- [GNU Make](https://www.gnu.org/software/make/) (on Windows: `winget install ezwinports.make`)

### Quick start

```bash
git clone https://gitlab.computing.dcu.ie/dev-ops-project/dev-ops-project.git
cd dev-ops-project
make build
make test
make run
```

Then open http://localhost:5000 in a browser.

### Make commands

| Command | What it does |
| --- | --- |
| `make build` | Builds the Docker image for the Flask app |
| `make test` | Runs the pytest suite inside a Docker container, then removes it |
| `make run` | Starts the app in the background with Docker Compose on port 5000 |
| `make clean` | Stops the containers and removes volumes and temporary files |
| `make help` | Lists all available commands |

`make test-local` runs the tests with your local Python instead of Docker (needs `pip install -r requirements.txt`).

### Using the service

| Request | Result |
| --- | --- |
| `POST /` with form field `url` | Creates a short link and returns it |
| `GET /<code>` | Redirects to the original URL and increases its hit count |
| `GET /<unknown code>` | **404** Not Found |
| `POST /` with an invalid URL | **400** Bad Request |
| `GET /health` | **200** `{"database": "ok", "status": "ok"}` |
| `GET /urls` (**All URLs** in the menu) | Lists every link with its hit count; links can be updated or deleted |
| `POST /api/shorten` with JSON `{"url": "..."}` | JSON API: creates a short link (**201**) |
| `GET /api/stats` | JSON API: total links and total hits |

Examples with curl (bash, or Git Bash on Windows):

```bash
curl -X POST -H "Content-Type: application/json" -d '{"url": "https://www.dcu.ie"}' http://localhost:5000/api/shorten
curl http://localhost:5000/api/urls
curl http://localhost:5000/api/stats
curl http://localhost:5000/health
```

### CI

Every push to a merge request or to `main` runs the GitLab pipeline in `.gitlab-ci.yml`, which installs the dependencies and runs the test suite. A merge request is only merged when the pipeline is green.

### Project layout

```
app.py               Flask app: web pages (home, All URLs), redirect and /health
api.py               JSON API under /api
services.py          Logic: validation, shortening, resolving, hits, stats
db.py                SQLite connection and table setup
templates/           HTML pages (base layout, home, All URLs)
static/              CSS
tests/conftest.py    Shared test setup (separate test database, test client)
tests/test_app.py    Tests for the web pages, redirects and /health
tests/test_api.py    Tests for the JSON API
Dockerfile           Image for the Flask app
docker-compose.yml   Runs the app container on port 5000
Makefile             build / test / run / clean commands
.gitlab-ci.yml       GitLab CI pipeline
```

