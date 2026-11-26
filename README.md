# Team Board

A small Flask app for practising CI with GitHub Actions. People pin short notes to a shared board:

- **PostgreSQL** stores the notes.
- **Redis** counts page views.
- **GitHub Actions** lints the Python code, runs the tests against real PostgreSQL and Redis,
  then builds the Docker image and pushes it to Docker Hub.

Deployment (CD) is not included yet: it will be added once there is a server.

## Project structure

```
team-board/
├── app/
│   ├── __init__.py          # create_app(): reads the config from environment variables
│   ├── db.py                # PostgreSQL: notes table, add_note(), list_notes()
│   ├── cache.py             # Redis: visit counter
│   ├── routes.py            # pages: /, POST /notes, /health
│   ├── templates/           # HTML (Jinja2): edit these to change the UI
│   │   ├── base.html
│   │   └── index.html
│   └── static/style.css     # all the styles; colours are variables at the top
├── tests/                   # pytest tests (need PostgreSQL and Redis)
├── .github/workflows/ci.yml # the CI pipeline
├── Dockerfile
├── compose.yaml             # local development: app + PostgreSQL + Redis
├── requirements.txt         # app dependencies
├── requirements-dev.txt     # + pytest and ruff
└── pyproject.toml           # Ruff and pytest settings
```

## Run it locally

You only need Docker:

```bash
docker compose up --build
```

Open http://localhost:8000, pin a note, and refresh to see the visit counter go up.
Stop with `Ctrl + C`, then `docker compose down` to remove the containers (add `-v` to delete the data too).

## Run the checks locally (the same ones as the pipeline)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

# Lint
ruff check .
ruff format --check .        # run "ruff format ." to fix formatting automatically

# Tests: start PostgreSQL and Redis on localhost, run pytest, then clean up
docker run -d --name test-pg -e POSTGRES_USER=app -e POSTGRES_PASSWORD=app -e POSTGRES_DB=app -p 5432:5432 postgres:16
docker run -d --name test-redis -p 6379:6379 redis:7
sleep 5
pytest -v
docker rm -f test-pg test-redis
```

## Set up the pipeline

### 1. Create a Docker Hub access token

1. Log in to https://hub.docker.com.
2. Go to **Account settings > Personal access tokens > Generate new token**.
3. Give it **Read & Write** access and copy the token (it is shown only once).

### 2. Add the settings to GitHub

In your GitHub repository: **Settings > Secrets and variables > Actions**.

| Tab | Name | Value |
| --- | --- | --- |
| Variables | `DOCKERHUB_USERNAME` | Your Docker Hub username (lowercase) |
| Secrets | `DOCKERHUB_TOKEN` | The token from step 1 |

Or with the GitHub CLI:

```bash
gh variable set DOCKERHUB_USERNAME --body your-username
gh secret set DOCKERHUB_TOKEN
```

### 3. Push the code

```bash
git init
git add .
git commit -m "Team Board with CI"
git branch -M main
git remote add origin https://github.com/YOUR_USER/team-board.git
git push -u origin main
```

Open the **Actions** tab to watch the pipeline. On the first push to `main`, Docker Hub creates the
repository `your-username/team-board` automatically.

## What the pipeline does

| Job | Runs on | What it does |
| --- | --- | --- |
| **Lint Python** | Every push and pull request | `ruff check` (errors, likely bugs, import order) and `ruff format --check`, on Python files only |
| **Test** | Every push and pull request | Starts PostgreSQL 16 and Redis 7 as service containers, runs `pytest`, uploads `report.xml` |
| **Build and push image** | After lint and test pass | Builds the image on every run; **pushes** it to Docker Hub only on `main` |

Images pushed from `main` get two tags:

- `your-username/team-board:sha-1a2b3c4`: the exact commit. Use this one to deploy.
- `your-username/team-board:latest`: the newest build of `main`.

On pull requests the image is built but not pushed, so a broken Dockerfile is caught before merging.

Try the published image on any machine with Docker:

```bash
docker pull your-username/team-board:latest
```

## Updating the UI

- **Text and layout:** edit `app/templates/index.html` (the page) and `app/templates/base.html` (the frame).
- **Colours and fonts:** edit the variables at the top of `app/static/style.css`.
  The light and dark themes each have their own block.
- **Board title:** set the `APP_TITLE` environment variable, for example in `compose.yaml`.

Then commit and push: the pipeline tests the change and publishes a new image.
If you change text that the tests look for, update `tests/test_app.py` too.

## Next step: CD

When a server is available, add a deploy job after `build` that pulls the `sha-` tag on the server and
restarts the container (see the GitHub Actions guide, section 13).
