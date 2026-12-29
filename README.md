# JuniCV

JuniCV generates a complete one-page CV for a junior software developer, written for one specific job posting. It uses the candidate's existing CV and the code in their GitHub account, and returns a finished PDF.

Final project for the course Applied AI Programming, FMI, 2026/2027. **Status:** the design is complete, the implementation has started.

## Proposal

### Problem

A CV works best when it is written for the job: it shows the experience, projects and skills that this employer asks for, on one page. For a junior developer this is difficult:

- **Every job needs a different CV.** For each application the candidate has to read the requirements, choose what to show, rewrite the texts and fit everything on one page again.
- **The strongest evidence is hidden in code.** Juniors have little work experience, so their projects matter most. An old CV describes them briefly or not at all, and README files are often missing or outdated.
- **General AI chats write without evidence.** A model that sees only the old CV and the posting can add skills that the candidate does not have.

### Solution

JuniCV reads the CV, the GitHub projects and the posting, finds out what the candidate can prove for this job, and generates the whole CV from it. After each stage the candidate confirms or corrects the result.

![Process in five stages: Profile, Projects, Job, Selection and CV. In each stage the system makes a proposal and the user corrects or confirms it.](assets/process.svg)

**What the generated CV contains**

| Section | How it is made |
|---|---|
| Contacts, education, languages | Taken from the form, which is filled in from the existing CV or by hand |
| Work experience | Taken from the form and rewritten for the job, without adding facts |
| Projects | One to three projects that fit the job best. The descriptions are written from their code |
| Skills | Chosen and ordered for the job, only from skills found in the profile and the code or confirmed by the user |
| Certificates and courses | Only those relevant for the job |

**How projects are chosen.** Three criteria are compared in this order: what the project proves for the job, how much of it is the candidate's own work, and whether it is in the field of the company.

The existing CV and the posting can be in any language. The generated CV is in English.

### Main scenario

A junior developer applies for a backend position.

1. They sign in with GitHub and upload their existing CV as a PDF. The system turns it into a form, points out unclear or missing information, and the user corrects it.
2. The system reads the GitHub account, joins repositories that belong to one product, and describes each project. The user confirms which projects to use.
3. The user pastes the job posting. The system extracts the requirements and looks for evidence in the profile and in the code. For each requirement the user sees *Proven*, *Similar* or *Not found*, and can correct it.
4. The system proposes the content of the CV and explains each choice. The user switches items on or off.
5. The system writes the texts and builds the page. The user edits them, can request a new version of a single text, and downloads the PDF.

For the next job the user starts at step 3 and gets a different CV from the same profile.

### Architecture

![Architecture: a React application in the browser communicates over REST and server-sent events with a FastAPI backend, which contains the process steps, the AI layer, the PDF export and the GitHub reader. Data is stored in PostgreSQL. External services are the language models and GitHub.](assets/architecture.svg)

| Part | Technology | Responsibility |
|---|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS | The five screens, live progress of the analysis |
| Backend | Python, FastAPI, Pydantic | Process steps, rules, validation of all data |
| AI layer | Pydantic AI | One interface to Anthropic, OpenAI and local Ollama models. The model can be set separately for each step |
| Database | PostgreSQL | Profiles, projects, stored code, postings, CVs |
| GitHub access | GitHub App, REST API | Sign-in, read-only access to repositories |
| PDF | pdfplumber, Playwright | Reading the existing CV, creating the new one |
| Deployment | Docker Compose | Starting all parts together |

### Techniques used

| Technique | Use in the project |
|---|---|
| **LLM API integration and prompt engineering** | Separate prompts for reading the CV, describing repositories, reading the posting, finding evidence, choosing the content and writing. Each call receives only the context it needs. Provider and model can be set for each step |
| **Structured outputs and validation** | Every answer follows a Pydantic schema. The program also checks the content, for example that a quoted line of code exists. An invalid answer goes back to the model with the error |
| **Tool integration** | To examine a project, the model decides itself which files to open, with three read-only tools: `list_repo_files`, `search_code`, `read_file` |
| **AI UI/UX** | Live progress by streaming, a reason for every proposal, user control after each stage, partial results and a new attempt after an error |
| **Guardrails** | Text from CVs, postings and repositories is treated as data, not as instructions, to limit prompt injection. The tools can only read, and only within one project |
| **Cost management** | A limit of tool calls per task, saved results that are used again for the next job, and a record of tokens for every call |

## Screenshots and video

*Will be added with the first working version.*

## Getting started

**You need** Git and [Docker](https://docs.docker.com/get-started/get-docker/) with Docker Compose. Docker has to be running, and the ports 5173 and 8000 have to be free.

```bash
git clone https://github.com/ai-programming-fmi-project/junicv.git
cd junicv
git switch dev
cp .env.example .env
docker compose up --build
```

The first time, create the tables and load an invented example profile. Run this in a second terminal, in the same folder, while the project is running:

```bash
docker compose exec backend python -m app.reset_database
```

Run it again when a table or a contract has changed, or when you see an error such as `relation ... does not exist` or a `ValidationError` while saved data is read. **It deletes all data in your local database.**

Then open <http://localhost:5173>. The page shows "Backend answers". The API is at <http://localhost:8000>, with its documentation at <http://localhost:8000/docs>.

All values in `.env` can stay empty for now. `Ctrl+C` stops the project, and the data in the database is kept.

## Team

- Kristiyan Bogdanov ([@KristiyanBogdanov](https://github.com/KristiyanBogdanov))
- Yasen Angelov ([@yse33](https://github.com/yse33))
