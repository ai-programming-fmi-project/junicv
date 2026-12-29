# JuniCV process

This document says what the program does in each step, what it checks and what it saves. It is the main source for every ticket. The idea is in [concept.md](concept.md), and the reasons are in [decisions.md](decisions.md). If a rule changes, change it here in the same pull request.

## Who does a step

| Mark | Meaning |
|---|---|
| **You** | The person who makes a CV. Also called "the user" |
| **AI** | A call to a language model |
| **Program** | Our own code, without a model |

## Words used here

| Word | Meaning |
|---|---|
| **Repository** | One GitHub repository |
| **Project** | One product. It has one or more repositories, for example a server and a mobile app. It can also have none, when it stands only in the uploaded CV |
| **Form** | The user's data on screen 1: jobs, education, projects, skills and so on. After step 3 it replaces the uploaded CV as the source |
| **Profile** | Everything saved about one user: the form and the projects. It is used again for every new job |
| **Posting** | The text of one job advertisement |
| **Requirement** | One thing that the posting asks for, for example "Java" or "a degree in progress" |
| **Daily task** | Concrete technical work that the posting describes but does not list as a requirement |
| **Proof** | A place that shows a requirement is met: a job, a school, a certificate, or a line of code in a project |
| **Proven, Similar, Not found** | The three possible answers for a requirement, explained in step 11 |
| **Project review** | One AI call that reads the code of one project for one job, in step 11b |
| **Depth** | How serious the work in a project is: small, solid or deep. Judged in the project review |
| **Achievement** | Something a project has reached and that can be named: a prize, a grade, a number of users. "Finished" or "it works" is not an achievement. Most projects have none, and that is normal |
| **Role** | What the user did in a team project |
| **Grouping hint** | A fact found by the program that suggests two repositories belong to one project, in step 5. It helps the AI and decides nothing alone |
| **Ticked project** | A project the user has kept on screen 2. Only ticked projects are read and can be chosen |
| **Chosen project** | One of the 1 to 3 ticked projects that go into the CV for this job |
| **Quote** | Words copied exactly from a source. The program can check that they are really there |

## The example in this document

Everything here is invented. A computer science student applies as a junior backend developer at a delivery company. The posting asks for Java, relational databases, message queues, and a degree in progress.

| Project | Repositories | What it is |
|---|---|---|
| Parcel tracker | `parcel-api`, `parcel-mail`, `parcel-web` | Team of three. Java services that send each other messages |
| Library API | `library-api` | Built alone. Java and PostgreSQL |
| Weather station | `weather-box` | Built alone. A device with sensors. Won a school prize |
| Homework | `oop-homework` | Exercises for a course |

## Overview

| Screen | Steps |
|---|---|
| 1. Profile | 1 Sign in, upload CV (You) · 2 Read the CV (AI) · 3 Check the form (You) |
| 2. Projects | 4 Read GitHub (Program) · 5 Group and describe (AI) · 6 Apply the rules (Program) · 7 Tick projects (You) · 8 Store the code (Program) |
| 3. Job | 9 Paste the posting (You) · 10 Read the posting (AI) · 11 Look for proof (AI) · 12 Correct the proof (You) |
| 4. Selection | 13a Projects, 13b Skills, 13c Certificates (AI) · 14 Decide (You) |
| 5. CV | 15 Write (AI) · 16 Check language, on request (AI) · 17 Edit (You) · 18 Rewrite, on request (AI) · 19 Make the PDF (Program) |

### AI calls and tools

| Step | Calls | Tools |
|---|---|---|
| 2 Read the CV | 1 | none |
| 5 Group, describe | 2 different requests at the same time; describing runs in parts of 10 repositories | none |
| 10 Read the posting | 1 | none |
| 11a Proof in the profile | 1 | none |
| 11b Project review | 1 per ticked project, 5 at a time | the three code tools, 10 calls at most |
| 13a, 13b, 13c | 3 at the same time | none |
| 15 Write a project | 1 per chosen project | the three code tools, 10 calls at most |
| 15 Write a job | 1 per job | none |
| 16 Language check | 1, only on request | none |
| 18 Rewrite | 1 per request | for a project the three code tools, 5 calls at most |

**The three code tools:** `list_repo_files`, `search_code`, `read_file`. They only read, and only the repositories of one project. The limits stand in one settings file. Our own tool code counts. After the last allowed call the tool answers "limit reached, answer with what you have", so the model can still finish. The limit of the library is set a little higher and only stops a run that ignores this.

### Rules for every AI call

- Text from outside (CV, posting, README, code) stands in marked blocks. The prompt says that it is data.
- The answer has a Pydantic schema. The program checks it, sends the exact error back, and stops after three attempts in total.
- Each call has a time limit and pauses when the provider says "too many requests".
- If it still fails, the step shows what is missing and "Try again". Finished work stays saved, nothing is lost.
- Model, tokens, tool calls, cost if known, status and error are saved in `ai_task`.
- All calls go through Pydantic AI.
- **Provider and model are chosen per step.** Reading a CV, reviewing code and writing texts are different tasks, so each AI step has its own setting and is measured on its own cases. 5A and 5B, 11a and 11b, 13a, 13b and 13c, and projects and jobs in step 15 count as separate steps.

## Screen 1: Is this true about me?

### 1. Sign in with GitHub and upload the CV (You)

| | |
|---|---|
| Sign-in | Required, see [Sign-in](#sign-in). Only the signed-in account is read |
| CV | A PDF. Without one the form is empty and is filled in by hand |
| PDF to text | `pdfplumber` |
| Scanned PDF | No text at all: the message comes at once. If step 2 finds no job, school, project or skill, the same message appears: "We could not read a CV in this file. Paste the text or fill in the form." |
| Photo | Optional, empty by default, never sent to AI. Made smaller: at most 500 pixels, about 50 KB |
| A newer CV later | Replaces the form after a question. No merging |
| On screen later | File name, date, number of pages, "Replace" |
| Saved | `profile`: CV text, file name, page count, upload time, photo. Not the PDF |

### 2. Read the CV (AI)

| | |
|---|---|
| Input | The CV text, in any language |
| Form | Jobs, education, projects, certificates, courses, skills, languages, contacts. Each job and project also has the technologies that its own text names. A project has an achievement only if the CV states one |
| Language | The form is always in English. AI translates and adds nothing. Company names are not translated |
| Suggestions | Fix, Choose or Question, see below. No limit |
| Program checks | Every entry quotes words from the CV, in the original language. Every suggestion points to an existing field. Dates are valid |
| On an error | After three attempts the form opens with what is valid |
| Saved | `profile`: form and suggestions |

| Suggestion | When | Example | Buttons |
|---|---|---|---|
| Fix | One value is clearly wrong | "Javascrpt" in the skills | Accept, Reject |
| Choose | The CV contradicts itself | The header says August, the text says October | August, October, Other |
| Question | A useful field is empty and only the user knows | "What did you build yourself?" | Text field, Skip |

Each suggestion belongs to one field and changes only that field. Open suggestions never block the user.

### 3. Check the form (You)

The user answers suggestions and edits any field. From here on **the form is the only source**, not the PDF. Saved in `profile`, with a mark on what the user changed.

## Screen 2: Which projects are mine?

### 4. Read GitHub (Program)

| | |
|---|---|
| Repositories | Own ones, and those of others where the user has commits (GitHub's commit search by account name) |
| Identity | Owner, name, address, public or private, default branch, hash of the last commit |
| Description | Description, topics, README, link to a running demo |
| Origin and time | Fork and of which repository, archived, first and last commit |
| Technologies | Languages from GitHub, contents of dependency files (`package.json`, `pom.xml`, `build.gradle`, `pyproject.toml`, `requirements.txt`, `pubspec.yaml` and similar), `docker-compose.yml`, `Dockerfile`, `.gitmodules` |
| Files | Paths and sizes only. The code is taken in step 8 |
| People | Commits per GitHub account |
| Own files | Only in team repositories: which files the user changed. One request per commit, at most the newest 100 |
| Branch | The default one. If GitHub finds no programming language in it and other branches exist, the branch with the newest commit |
| Not used | Stars, watchers, the size that GitHub reports |
| Saved | `repository`. Read again only when the hash of the last commit has changed |

**Commits without an account.** GitHub links a commit to an account by its e-mail. If no account has that e-mail, the commit is not linked. In the user's own repositories such commits count as the user's. In other people's repositories they do not count.

### 5. Group and describe the repositories (AI)

**Why:** GitHub shows repositories, but a CV shows projects. This step finds which repositories form one project, and what each repository is.

Two different requests run at the same time. Both use only what step 4 saved.

#### Request A: which repositories belong together?

The answer contains only projects made of **two or more** repositories. Each gets a name and one sentence. It also says which project from the CV belongs to which repositories. A repository in no group is a project of its own.

*Example:* `parcel-api`, `parcel-mail` and `parcel-web` become the project "Parcel tracker".

If the AI is not sure, it does not join them. The user gets a question in step 7: "Is `parcel-old` part of Parcel tracker?"

**Grouping hints.** Names and README files are often not enough. So the program first compares the repositories and gives the AI a list of facts. A hint is only a sign. The AI decides what it means.

| Hint | The program adds it when | Example | How strong |
|---|---|---|---|
| `submodule` | Repository A includes repository B through its `.gitmodules` file | `parcel-web` includes `parcel-api` | Strong |
| `name_found` | The name of B stands as a whole word in the README, a dependency file, `docker-compose.yml` or the settings of A. The hint contains that line | `docker-compose.yml` of `parcel-api` has the line `image: parcel-mail` | Depends on the line. A repository called `images` is often found by accident |
| `same_team` | A and B have the same owner and exactly the same people with commits, more than one | The same three people in both | Weak. A team can build several products |
| `period` | Always given: the dates of the first and last commit | Both from March to June 2025 | Weak. Useful only together with another hint |

#### Request B: what is each repository?

For every repository the answer contains:

- **Type**, one from the table below, with a quote that shows it.
- **One sentence** on what it is.
- **Technologies**, with the name used in a CV. The dependency `spring-kafka` becomes "Kafka". Each name must point to an existing dependency or file ending, so the AI cannot invent one. We keep no list of libraries.
- **Achievement**, only if the README states one. Usually empty.

| Type | Meaning | Ticked at the start? |
|---|---|---|
| `product` | One application, library, tool, game, website or data analysis. Also a course project, diploma, hackathon entry or job assignment | Yes |
| `exercises` | Many small separate tasks: homework, labs, puzzles | No |
| `materials` | Text for reading: lectures, notes, lists of links, a written thesis | No |
| `settings` | Personal settings or a profile page | No |
| `no_code` | Only pictures, documents or data files, or an empty start | No |
| `unclear` | The text does not show what it is | Yes, the user decides |

**Program checks:** no repository is in two groups. The quote is in the name, description or README. Without a valid quote the type becomes `unclear`.

**Saved:** `project` with its name and sentence. Type, quote, sentence, technologies and achievement in `repository`. The program joins the technologies of all repositories of a project, also after the user joins or splits projects.

### 6. Apply the rules (Program)

**Why:** the user should not start with 40 ticked repositories. This step decides which projects are ticked when screen 2 opens. The user can change every tick.

The AI does not decide this. In step 5 it only named a type. The table below decides, so the same facts always give the same ticks. The first rule that fits is used.

| Order | The project | Ticked? | Reason shown to the user |
|---|---|---|---|
| 1 | is only in the CV and has no repository | Yes | "From your CV, no repository." |
| 2 | has no commits by the user | No | "No commits by you." |
| 3 | has only repositories of the types `exercises`, `materials`, `settings` or `no_code` | No | The type and the quote, for example "Exercises: 'Homework for the OOP course'" |
| 4 | is anything else | Yes | "17 of 17 commits are yours." |

These are **not** reasons to leave a project out: unfinished, old, small, few commits. A weak project loses later, when projects are compared for a real job.

**Saved:** `project`: suggested, rule, reason.

### 7. Tick the projects (You)

| | |
|---|---|
| The user | Changes ticks, joins or splits projects, answers "Is A part of B?" |
| After joining | The project takes the name and sentence of its first repository. Both can be changed |
| Role | Filled in by counting, no AI. Alone: "Built alone". In a team: the folders where most of the user's changes are |
| Limit | 0 to 20 ticked projects. With none, steps 11b and 13a are skipped and the CV has no projects section |
| Saved | `project`: included. The user's decision always wins over a rule and is remembered |

From here on the unit is a **project**: one product with one or more repositories.

### 8. Store the code (Program)

| | |
|---|---|
| How | One archive per repository of a ticked project, read in memory. Nothing is run |
| Kept | Source code, tests, README, SQL, dependency and build files |
| Skipped | 1. Everything that is not text, found by content<br>2. Text over 100 KB<br>3. Data tables, licences, lock files<br>4. Libraries and build results, such as `node_modules` and `target`; `android`, `ios` and similar only next to a `pubspec.yaml`<br>5. Files with keys |
| When | In the background while the user pastes the posting, only if this commit is not stored yet. Step 11 waits if needed and shows it |
| On an error | The project keeps its README and file list. The user sees "Read only in part" |
| Saved | `repo_file`: path and text for one commit |

## Screen 3: What can I prove for this job?

### 9. Paste the posting (You)

The text of the posting is saved in `job`. A second job is a new row, and the profile stays the same.

### 10. Read the posting (AI)

| | |
|---|---|
| Output | Position, company, its field, technologies, requirements, up to 4 daily tasks |
| Posting | In any language |
| Requirement | Text in English; weight: must or nice to have; `profile_only`: true when no project could prove it, so for education, languages, certificates, courses and general years of experience; `years`: a number if given; the exact words from the posting |
| Splitting | Follow the posting's own list, one point gives one requirement. Split only when the parts need different proof: "Java and SQL" becomes two. "2 years with Node.js" is one requirement, Node.js, with years 2 |
| Daily tasks | Only concrete technical work that no requirement covers |
| Left out | What every developer has: basic programming, clean code, communication |
| Program checks | The exact words are in the posting. They are underlined on screen |
| Other language | If the posting asks for a CV in another language, the user sees a warning |
| Saved | `job` |

### 11. Look for proof (AI)

**Why:** a CV should show what fits the job. This step answers for every requirement: does the user have this, and where can we see it?

**Three possible answers:**

| Answer | Meaning | Example for "relational databases" |
|---|---|---|
| **Proven** | Exactly this thing is there. One place is enough. How much or how advanced it is belongs to depth, not here | Library API stores books in PostgreSQL |
| **Similar** | Another technology for the same purpose | A project that uses MongoDB, which is a database but not a relational one |
| **Not found** | Nothing shows it | – |

Code created by a template, such as the example test of a new app, is never proof.

#### 11a. Proof in the profile, one call

Compares all requirements with the form: jobs, education, certificates, languages, skills, and projects that are only in the CV. It opens no code.

If a requirement asks for years, the call compares them with the dates of the jobs. The user sees "2 years asked, your jobs show 3 months". The CV never claims the years.

#### 11b. Project review, one call per ticked project

Only for projects with a repository. The AI gets:

1. **The job:** position, company, field of the company, daily tasks, and the requirements that a project can prove. Requirements marked `profile_only`, such as a degree, are left out.
2. **The project:** sentence, README, technologies, number of files per ending, team size, own commits, role, achievement.
3. **The three code tools.** The AI itself decides what to search and which files to open.

It returns:

- for every requirement or daily task that the project supports: Proven or Similar, what shows it, file and line
- **depth:** small, solid or deep
- **field:** same as the company, related, or different

*Example, Parcel tracker:* "message queues: Proven, sends an event when a parcel arrives, `parcel-api/.../ParcelEvents.java`, line 42. Depth: solid. Field: same, deliveries."

#### Afterwards

| | |
|---|---|
| Team projects | The file list shows all files and marks those of teammates. Search and read return only files the user has changed. So a teammate's work can never become proof |
| Program checks | The quoted line exists in the stored file. Wrong proof goes back to the AI once and is then dropped |
| Joining | 11a and 11b become one table with one row per requirement. The best source gives the answer: Proven before Similar before Not found |
| While waiting | One line per project. Finished ones can already be opened |
| If a review fails | After 60 seconds or three attempts: "Could not be read" and "Try again". The project can still be chosen, with what steps 4 and 5 know |
| Saved | `project_review`; the joined table in `job` |

### 12. Correct the proof (You)

The user sees each requirement with its answer and sources by name, without files or lines. They can press "I have this" and say where, remove a wrong source, or change Similar to Proven.

Added proof is marked "confirmed by you". It counts for this job, joins the skills list in 13b, and step 15 may use the user's words for one point. Saved in `job`.

## Screen 4: What goes into the CV?

The AI makes three separate proposals at the same time: projects, skills, certificates. They do not depend on each other. If the user swaps a project, skills and certificates stay.

### 13a. Choose the projects (AI)

Which 1 to 3 ticked projects together show the most for this job? The AI compares the project reviews by three criteria, always in this order. It opens no files.

| Order | Criterion | Judged by |
|---|---|---|
| a | **Needs.** It proves things the job asks for or does every day, best those that the work experience does not prove yet | Requirements that are Proven or Similar, must or nice to have, and which of them no job of the user proves |
| b | **Own work.** A real share by the candidate, with enough depth to talk about for ten minutes | Own commits, team size, depth, and an achievement if there is one |
| c | **Same field as the company** | Same, related or different |

| | |
|---|---|
| How | Compare by a. Only projects close in a are compared by b. Only those still close are decided by c |
| How many | 1, 2 or 3. Another project goes in only if it proves something new |
| No achievement | Neutral, never a minus |
| Example | Parcel tracker is in: the only proof of message queues. Library API is in: proves relational databases in own work. Weather station is out: strong own work with a prize, but nothing this job asks for |
| Nothing fits | The one or two strongest by b, and the user sees "No project matches this job directly" |
| Only in the CV | Takes part, with proof from the user's words and depth "unknown" |
| Output | Every project in order, one sentence per criterion, chosen or not, the deciding criterion |
| Program checks | Every project once, 1 to 3 chosen, no unknown names |
| On screen | The chosen ones and the one or two closest. "Show all" opens the rest |
| Saved | `cv`, with the reasons |

### 13b. Choose the skills (AI)

The program first collects a numbered list of everything the user really has. The AI may only pick numbers from it, so it cannot invent a skill. Repeats are removed, and each skill remembers where it comes from:

1. technologies of each job and CV project, from step 2
2. technologies of all ticked projects, from step 5
3. the skills section of the CV, and what the user confirmed in step 12
4. technologies that the job names and step 11b has seen in the code

| | |
|---|---|
| Order | First what the job names, then the same kind of work, then main technologies of the projects |
| Only in the skills section | Offered only when the job asks for it, with the note "only from your skills list" |
| Output | 10 to 16 skills in order, each with a short reason, fewer if the list is shorter; left-out ones of the user with a reason |
| Program checks | Known numbers, no repeats, every skill that the job names and the list has is included |
| Saved | `cv` |

### 13c. Choose certificates and courses (AI)

The AI sorts each certificate into one of three groups:

| | |
|---|---|
| Direct | Proves something the job asks for. In, first. Exams with a score come before certificates for finishing a course |
| Related | Same kind of work with another technology. At most one, only when there is no direct one |
| None | Another field. Out |
| University courses | Only those relevant for the job, at most 6 |
| Output | In or out for each, with a short reason. The date is always shown |
| **Not final** | This rule is our first idea. The ticket tests it and may change it here |
| Saved | `cv` |

### 14. Decide what goes in (You)

| | |
|---|---|
| The user sees | One page with projects, skills, certificates, jobs and education. Jobs and education are on by default |
| The user can | Switch anything on or off, change the order |
| Role | Shown for a chosen team project, already filled in |
| Achievement | One optional field "Prize, grade, users?". Empty means that the CV says nothing about it |
| Only in the CV | One optional field "What did you build yourself, and with what?", when the CV says too little |
| Going back | If proof changes on screen 3, the suggestions are made again. The user's own switches stay |
| Generate again | Only items without a text are written. A text the user has edited is never overwritten. After a change of the profile, "Run again" also writes the texts of jobs again, except those the user has edited |
| Profile changed later | An older CV shows "Your profile has changed. Run again?" |
| Saved | `cv`; role and achievement in `project` |

## Screen 5: Is it written well?

### 15. Write the texts (AI)

| | |
|---|---|
| A project | Input: name, sentence, README, technologies, role, achievement, its proof, the job. Output: one sentence on what it is, two points, each with the line of code that shows it, and 3 to 5 technologies picked by number. The text never mentions the job |
| A project only in the CV | Only the user's words, no tools. One point is enough |
| A job | Only the user's words and the requirements that this job proves. Nothing is added |
| Printed by the program | Team size, and the achievement if there is one: "Team of 3. First prize at the school fair." |
| Not written by AI | Skills, certificates, courses, education |
| Program checks | Length, the quoted line exists, technologies are from the list |
| Saved | `cv` |

No program can check whether a sentence describes its line correctly. The user reads and decides.

### 16. Check the language, on request (AI)

Only on the button "Check language". Input: all texts of the CV. Output: old words, new words, reason. Nothing changes silently.

### 17. Edit (You)

The user accepts or rejects suggestions and edits any text. Saved in `cv`, with a mark on what the user changed.

### 18. Rewrite one part, on request (AI)

Step 15 again for one entry, with the request to choose other facts or other words. Only this entry, its proof and the job are sent, not the rest of the CV. The new text stands beside the old one, with Accept and Reject.

### 19. Make the PDF (Program)

HTML and CSS, printed by Playwright. The program counts the pages after every Generate. More than one: "Slightly too long. Switch something off, certificates first, or shorten a text." Nothing disappears by itself. The PDF is not saved.

## Sign-in

| | |
|---|---|
| How | "Sign in with GitHub", made with a GitHub App. We save the account number, not a password |
| Permission | Kept encrypted. When it ends, saved data still opens. Only reading GitHub asks for a new sign-in |
| Local start | `GITHUB_TOKEN` in `.env`: the program asks GitHub whose token it is and opens that profile |
| Kept | 90 days after the last visit. "Delete my data" deletes everything at once |
| Check first | That this sign-in can read public repositories and use the commit search without extra permission |

**Private repositories** come later (own ticket). Until then the program skips them, also when the token could read them. The user adds single repositories on GitHub's own page. We say that their code is stored and sent to the AI provider. The project has the note "This repository is private", and the user decides.

## What is saved

| Table | One row is | What it holds | Steps |
|---|---|---|---|
| `profile` | One signed-in account | Account number and name, last visit, CV text and file name, photo, JSON: form, suggestions | 1 to 3 |
| `repository` | One repository of one profile, at its last commit | Everything from step 4, type, quote, sentence, technologies, achievement | 4, 5 |
| `repo_file` | One text file | Repository, commit, path, text | 8 |
| `project` | One product of one profile | Name, sentence, repositories, the project of the form that it belongs to, suggested (tick from step 6), rule, reason, included (tick by the user), role, achievement | 5, 6, 7, 14 |
| `job` | One posting | Text, position, company, field, JSON: requirements, daily tasks and proof | 9 to 12 |
| `project_review` | One project read for one job | Depth, field, JSON: proof with file and line | 11 |
| `cv` | One document for one job | JSON: items with on or off, order, reason, who decided, text | 13 to 18 |
| `ai_task` | One AI call or download | Step, status, model, tool calls, tokens, cost, error | every AI step, 8 |

**Never saved:** the uploaded PDF, archives, files with keys, the finished PDF.
