# StudyBrew — Adaptive Academic Planner

StudyBrew is a full-stack academic planning application that turns syllabus PDFs, exam deadlines and available study time into actionable schedules. It helps students organize multiple subjects, track progress and redistribute unfinished work when plans change.

## Features

- Extract topics from text-based syllabus PDFs, or add and edit topics manually.
- Organize subjects, exam dates, assignments and academic deadlines.
- Customize topic duration, difficulty, priority and weekly study availability.
- Generate a unified schedule across subjects and pending assignments.
- Identify workload that cannot fit before its deadline.
- Regenerate schedules using recorded study progress.
- Track study sessions with a linked focus timer, calendar and analytics.
- Save work locally in the browser and export or restore JSON backups.
- Switch between light and dark themes.

## Screenshots

### Study desk
![Study desk dashboard](docs/screenshots/dashboard.png)

### Academic workspace
| Subjects | Assignments |
| --- | --- |
| ![Subject management](docs/screenshots/subjects.png) | ![Assignment management](docs/screenshots/assignments.png) |

### Calendar
![Academic calendar](docs/screenshots/calendar.png)

### Focus room
| Morning Brew | Midnight Brew |
| --- | --- |
| ![Focus timer](docs/screenshots/focus.png) | ![Dark focus timer](docs/screenshots/focus-dark.png) |

[Additional dark mode screenshot](docs/screenshots/darkmode.png)

## Architecture

```mermaid
flowchart TD
    A[React academic workspace] <-->|REST API| B[FastAPI]
    B --> C[PDF text extraction]
    C --> D[Rule-based topic extraction]
    B --> E[Greedy scheduling engine]
    A <-->|Workspace state| F[Browser localStorage]
    A <-->|Import and export| G[JSON backup]
```

The backend processes syllabus files and computes schedules. The frontend manages the workspace and records progress. No database, account or external AI service is required.

## Scheduling approach

The semester scheduler uses a greedy strategy:

1. Calculate remaining minutes for each topic from its estimated workload and completed study time.
2. Sort work by earliest deadline, then highest priority, then highest difficulty.
3. Allocate remaining work into each day's available minutes, splitting topics into sessions when needed.
4. Stop allocating a topic once its deadline is reached and report any remaining workload.
5. When the user regenerates a plan, preserve recorded study progress and schedule the remaining work.

This is a deterministic, rule-based heuristic, not a trained ML model or a globally optimal scheduling solver. Single-subject planning also allocates revision time when capacity permits; unified semester planning currently focuses on study and assignment workloads.

## Tech stack

| Layer | Technology |
| --- | --- |
| Frontend | React, JavaScript, CSS |
| Backend | Python, FastAPI, Pydantic, Uvicorn |
| PDF processing | PDFPlumber, regular expressions |
| Persistence | Browser localStorage, JSON |
| Backend testing | Python unittest |

## Run locally

Prerequisites: Python 3.11, Node.js and npm, Git.

```bash
git clone https://github.com/Ojashwi-06/AI-Study-Planner.git
cd AI-Study-Planner
cd backend
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Or on macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies and start the API:

```bash
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Open a second terminal from the repository root:

```bash
cd frontend
npm ci
npm start
```

Open http://localhost:3000. API documentation is available at http://localhost:8000/docs. The frontend defaults to http://localhost:8000; set REACT_APP_API_URL in frontend/.env if using a different backend URL.

## API endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | /extract-topics | Extract topics from a PDF |
| POST | /generate-ai-plan | Generate a single-subject plan directly from a PDF |
| POST | /generate-custom-plan | Schedule edited or manually entered topics |
| POST | /reschedule-plan | Redistribute remaining single-subject workload |
| POST | /generate-semester-plan | Schedule multiple subjects and academic tasks |

## Project structure

```text
backend/
  main.py
  requirements.txt
  planner/
    parser.py
    topic_extractor.py
    difficulty_estimator.py
    ai_scheduler.py
    semester_scheduler.py
  tests/
frontend/
  src/
    App.js
    App.css
  package.json
```

## Testing

From the backend directory with the virtual environment active:

```bash
python -m unittest discover -s tests -v
```

The backend suite contains 21 tests covering topic extraction, difficulty estimation, scheduling constraints, progress-aware rescheduling and semester planning.

From the frontend directory:

```bash
npm run build
```

## Limitations

- PDF extraction is heuristic and requires readable text; scanned PDFs are not supported.
- Workspaces are stored locally, without accounts or cross-device synchronization. Export a backup before clearing browser data.
- Scheduling uses estimated study time rather than measured mastery.
- Rescheduling is user-triggered, not automatic.
- The focus timer tracks study sessions, not assignment-specific progress.
- The application is intended for local use; there is no hosted demo.

## Author

Ojashwi Tomar — B.Tech Computer Science and Engineering, NIT Delhi.
