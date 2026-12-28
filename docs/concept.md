# JuniCV concept

JuniCV makes a one-page CV for a junior developer, for **one job posting**, from an old CV and the person's GitHub.

Words such as *project*, *proof* or *achievement* are explained in [process.md](process.md#words-used-here).

## Problem

Every job needs its own CV: other projects, other skills, other texts, again on one page. A junior has little work experience, so own projects say the most. Two things are hard:

1. **Choosing.** Which one to three of twenty repositories matter for this job?
2. **Describing.** Saying in two or three lines what was built, without exaggerating.

## Result

A complete CV, not only a choice of projects: contacts, work experience, projects, skills, education, languages, certificates and courses. The content is adapted to the job where this makes sense and printed as a one-page PDF.

## User

A student or junior developer with a GitHub account who applies for a job in software. The generated CV is in English. The uploaded CV and the posting may be in any language.

## Principles

- **AI proposes, the program checks, the user decides.** Every proposal has a reason.
- **Nothing is invented.** Every skill and project was stated by the user or seen in GitHub.
- **We help people, we do not police them.** The user's word is accepted and marked as such.
- **Missing is normal.** Many juniors have no prizes, certificates or jobs. The program never treats this as an error or a disadvantage.
- **Works with any provider.** The model is chosen per step, by measuring.

## The five screens

| Screen | Question for the user | Steps |
|---|---|---|
| 1. Profile | Is this true about me? | 1 to 3 |
| 2. Projects | Which projects are mine? | 4 to 8 |
| 3. Job | What can I prove for this job? | 9 to 12 |
| 4. Selection | What goes into the CV? | 13 and 14 |
| 5. CV | Is it written well? | 15 to 19 |

Screens 1 and 2 are done once. Screens 3 to 5 repeat for every new job. All steps are in [process.md](process.md).

## How projects are chosen

The AI compares the ticked projects by three criteria, always in this order:

1. **Needs.** The project proves what the job asks for or does every day.
2. **Own work.** A real share by the candidate, with enough depth to talk about.
3. **Same field as the company.** Decides only between projects that are close in 1 and 2.

One to three projects are chosen. A second or third goes in only if it proves something new.

## Data flow

```mermaid
flowchart LR
    CV[CV as PDF] --> RC[AI: read the CV]
    RC --> F[Form, checked by the user]
    GH[GitHub] --> RG[Read repositories]
    RG --> GD[AI: group and describe]
    GD --> T[Projects, ticked by the user]
    T --> SC[Store the code]
    JP[Job posting] --> RP[AI: read the posting]
    F --> PR[AI: look for proof]
    RP --> PR
    SC -->|read-only tools| PR
    PR --> CH[AI: choose projects, skills, certificates]
    CH --> D[Selection, decided by the user]
    D --> W[AI: write the texts]
    SC -->|read-only tools| W
    W --> E[Texts, edited by the user]
    E --> PDF[One-page PDF]
```

Between every AI step and the next one, the program checks the answer.

## Architecture

```mermaid
flowchart LR
    UI[React, TypeScript, Vite] -->|REST and SSE| API[FastAPI]
    API --> DB[(PostgreSQL)]
    API --> GHA[GitHub API]
    API --> PW[Playwright, PDF]
    API --> AI[AI layer with Pydantic AI]
    AI --> O[Ollama]
    AI --> A[Anthropic]
    AI --> OA[OpenAI]
```

- **Monorepo:** `backend/`, `frontend/`, `docs/`.
- **AI layer:** Pydantic AI for providers, structured answers, tools and retries. Around it a thin module of ours with the settings, the marked blocks and the cost log.
- **Database:** PostgreSQL in Docker Compose, 8 tables, JSON columns checked by Pydantic.

## Scope

| Milestone | Content |
|---|---|
| 0. Base | Repository, data contracts, AI layer, design, first model check |
| 1. Complete path | From sign-in to PDF, in the simplest useful form, then a first full run |
| 2. Better choices | Automatic grouping, suggestions, correcting proof, skills, certificates, texts for jobs, safety, final measurement |
| 3. Extras | Rewrite, private repositories, language check, photo, delete my data |
| 4. Finish | Demo and presentation |

**Not planned:** cover letters, CVs in other languages, reading LinkedIn, a match score in percent, advice whether to apply, warnings about keys in repositories.

## Known risks

| Risk | What we do |
|---|---|
| All tests so far used one small Claude model | Compare at least three models, also a local one, first on two steps and then in every AI ticket |
| The whole chain has never run from start to end | Build a simple complete path first, then test it with three real jobs |
| GitHub sign-in may not read public repositories without extra permission | Check first in the sign-in ticket |
| The tests used one real profile and invented ones | Add new cases to `spec.yaml` while building |
