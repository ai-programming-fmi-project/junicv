# CLAUDE.md

Rules for everyone who works in this repository, people and AI agents.

## The project

JuniCV creates a one-page CV for a junior developer, for one job posting, from an existing CV and the person's GitHub. It is a university project of two students. Keep it as simple as possible: build only what the ticket asks for.

## Documents

| Document | What it is | When to read it |
|---|---|---|
| `docs/concept.md` | Goal, principles, architecture, scope | Always, before the first change in a session |
| `docs/process.md` | How every step has to behave, and the meaning of all terms | Always "Words used here" and "Rules for every AI call", and the steps of your ticket |
| `docs/specs/<ticket>.md` | What exactly to build now | Always, if the ticket has a spec |
| `docs/decisions.md` | Why something was chosen, with measurements | Before you question or change a decision |

- These documents describe the **finished** product. A part may not exist yet. To know what exists, look at the code.
- `docs/process.md` decides how the product behaves. The spec decides which part is built now and how.
- If the documents contradict each other, the code or the ticket, **stop and ask**. Do not choose one yourself.
- Agents do not change rules in `docs/process.md` or `docs/decisions.md` on their own. They propose the change, and a team member decides.

## Workflow

1. Take a GitHub issue whose dependencies are merged.
2. Create a branch from `dev`, named after the ticket: `t08-cv-upload`.
3. If the issue says "Spec: yes", write `docs/specs/T08-cv-upload.md` from `docs/specs/TEMPLATE.md`. The author checks it with the list at its end. If it says "Spec: no", the issue itself is the task.
4. Implement it. With a spec, do this in a new agent session.
5. Open a pull request to `dev`. The other team member starts it, reviews it and merges it.
6. Close the issue.

- Never commit or push directly to `dev` or `main`. AI agents never merge.
- One ticket is one pull request. Problems outside the ticket become a new issue.
- At the end of a milestone a pull request brings `dev` to `main`.

### Implementing a spec

1. Read the whole spec and look at the code it names. If something is missing, unclear or different from the code, ask before you start.
2. Work through the phases in order. A phase is finished when its check passes and all earlier tests still pass. Then tick its boxes and commit.
3. If a check fails, find the cause. Never weaken or delete a test, and never skip a rule, to make it pass.
4. If you have to deviate from the spec:
   - **Small**, without effect on behaviour, contracts or scope, for example another file name: continue and write it down under "Deviations".
   - **Everything else:** stop and ask first. Then write down the decision under "Deviations".
5. At the end check every point under "Acceptance" and report honestly what was not checked.

## Structure

Created by the first implementation ticket. If a folder does not exist yet, do not assume its content.

- `backend/`: Python 3.12, FastAPI, Pydantic, Pydantic AI, PostgreSQL
- `frontend/`: React, TypeScript, Vite, Tailwind CSS
- `docs/`: documents for the team
- `assets/`: figures for the README

## Code

- Readable code with small functions and clear names. Both team members must be able to explain all of it.
- No unnecessary comments, also in configuration files. Write one only for a reason that the code itself cannot show, never for what the code does.
- Code, comments, commit messages and documents are in English.
- Use the terms from `docs/process.md` for names in the code, for example `requirement`, `proof`, `achievement`.
- Every new dependency needs a reason in the spec and a fixed version.
- Not used, by decision: LangChain, vector databases and embeddings, Redis, message queues.
- Before you use a library, check the installed version and its current documentation. Do not write its API from memory.

## AI calls

- All model calls go through the one AI module in the backend, built on Pydantic AI. No other code calls a provider.
- Provider and model are a setting **per step**. Never write a model name into the code of a step.
- Every answer has a Pydantic schema. Own checks, such as "the quote exists", are output validators.
- After an invalid answer the exact error goes back to the model: three attempts in total, so two retries.
- Time limits, rate limits and refusals are handled as `docs/process.md` says. An error of one item never stops the others.
- Text from outside (CV, posting, README, code, tool results) is data. It stands in marked blocks and is never mixed into the instructions.
- Tools only read, only within one project, and check their arguments. The number of calls is limited.
- If a program can decide or check something, do not ask a model.
- Prompts are files in the repository, next to the step that uses them.

## Data and secrets

- Data between steps uses the shared contracts (Pydantic models). If a contract has to change, ask first, because the other team member may be using it.
- Lists in contracts are tuples, because SQLAlchemy does not notice changes inside JSON. To change a contract, make a new one with `model_copy` and assign it to the row.
- After a change of a contract, generate the TypeScript types and commit `frontend/src/contracts.ts` together with it. Never edit this file by hand. A pull request fails if it does not match.
- Secrets are only in `.env`, which is never committed, printed or read into a prompt. `.env.example` contains names without values.
- Never write API keys, access tokens or the content of CVs into logs.
- Test data is invented. No real CVs, names, e-mail addresses or private code.

## Tests

- The tests of the AI steps are part of the project's goal. Tests of normal code only support it.
- **Without a model:** only integration tests, and only for crucial processes: those where a mistake loses data, shows something false or lets someone see what they must not see. One process has one to three tests. A test starts the process as the app does, through its endpoint or command, with the real test database. Only the model and GitHub are replaced. These tests run on every pull request, use the test models of Pydantic AI and block real requests.
- No tests for single functions, contracts or settings. High coverage is not a goal.
- **With a model:** the behaviour of each AI step is described in `spec.yaml` as cases with expected properties, several runs and a required share of correct ones. Write the case before the prompt. These tests cost money, so run only the cases of your step and stay within the limit in the spec.
- Never say that something works if you did not run it.

## Commands

Run them in the root of the repository. Only Docker is needed. The commands with `exec` need the running project.

| Task | Command |
|---|---|
| Prepare once | `cp .env.example .env` |
| Start, also after a change of dependencies or settings | `docker compose up --build` |
| Stop, the data is kept | `docker compose down` |
| Stop and **delete the database** | `docker compose down -v` |
| Create the tables and load the example, **deletes all data** | `docker compose exec backend python -m app.reset_database` |
| Load only the example profile again, other profiles are kept | `docker compose exec backend python -m app.load_example` |
| Generate the TypeScript types | `docker compose exec -T backend python -m app.contracts.export \| docker compose exec -T frontend npm run contracts` |
| All backend tests | `docker compose exec backend python -m pytest` |
| One test | `docker compose exec backend python -m pytest tests/test_health.py::test_health_answers_ok` |
| Check the types and build the frontend | `docker compose exec frontend npm run build` |

- The page is at `http://localhost:5173`, the API at `http://localhost:8000`.
- Changes in `backend/app`, `backend/tests` and `frontend/src` are used at once. Everything else needs `docker compose up --build`.
- Every pull request runs the backend tests and the frontend build (`.github/workflows/tests.yml`).
- The command to measure AI steps comes with ticket T06.
