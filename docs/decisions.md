# JuniCV decisions

What we chose, why, and what we measured. The words are explained in [process.md](process.md#words-used-here). New decisions are added at the end.

## How to read the numbers

Before the project started, we tried the main AI steps with small throwaway scripts (December 2026). There were two kinds of test cases:

- **One real GitHub profile** with 9 projects and 5 job postings. The owner of the projects said which choice is right.
- **Invented cases**, written by another AI that did not see our prompts: 14 people with a job and the right projects, and 10 developers with the right groups of repositories.

"28 of 28" means: we ran the step 28 times, and 28 answers were the expected ones. We used one small Claude model. The numbers show which option is better. They do not promise the same quality for every user or for another model.

## Technology

| Decision | Why |
|---|---|
| FastAPI and Pydantic | Known from the course. Pydantic also checks the answers of the models |
| React, TypeScript, Vite, Tailwind | Known from week 4 of the course |
| PostgreSQL, 8 tables with JSON columns | Up to 20 project reviews finish at almost the same time, and SQLite allows only one write at a time. Requirements, proof and CV items are always loaded together with their job or CV, so they need no tables of their own |
| No Redis | Nothing needs it. The state is in PostgreSQL |
| Pydantic AI for all model calls | See decision 17 |
| `pdfplumber` for reading PDFs | On five real CVs it broke no words and gave 21 of 21 dates right. PyMuPDF broke words in two of them and has an AGPL or paid licence. `pypdf` gave 19 of 21 dates |
| Playwright for making the PDF | The preview and the PDF use the same HTML |
| Every saved row belongs to one user | Sharing public repositories between users would save a download but needs extra rules |

## AI steps

### 1. AI compares projects, not embeddings (step 13a)

**Question:** can we find the right projects by comparing vectors (embeddings) of requirements and project descriptions? That is cheaper than asking a model.

| Test | Embeddings (`bge-m3`) | AI with our three criteria |
|---|---|---|
| Right projects for 14 invented people | 3 of 14 | 28 of 28 (each case twice) |
| Right projects for 5 real jobs | 2 or 3 of 5 | 5 of 5 |

**Decision:** no embeddings. Similar words do not mean that a project fits. Also, there is nothing to search in: all facts about 9 projects fit into about 1,900 tokens.

### 2. AI compares projects, not a formula (step 13a)

**Question:** can the program simply count how many requirements a project proves?

**Measured:** counting was right for 3 of 5 real jobs and 10 of 14 invented people. AI was right in 5 of 5 and 28 of 28.

**Decision:** AI compares. Counting treats every requirement as equally important.

### 3. One project review per project (step 11b)

**Question:** should one AI call look at all projects, or one call per project?

| | One call for all | One call per project |
|---|---|---|
| Right projects at the end | 53 of 54 | 32 of 33 |
| Can judge how deep a project is | No, about one tool call per project | Yes, up to ten tool calls each |
| Cost for 9 projects | about $0.003 | about $0.025 |

**Decision:** one call per project, although the choice is about equally good. Depth is part of our second criterion, and the user sees better proof.

### 4. One place in the code is enough for "Proven" (step 11)

**Question:** when does a requirement count as proven?

| Rule given to the AI | Right answers |
|---|---|
| No special rule | 3 of 4 |
| One place is enough | 8 of 8 |
| The AI first writes what would count for each requirement | 0 of 4 |

**Decision:** one place is enough. Before, the AI sometimes found the right line but called it too small. How much there is belongs to depth.

### 5. A project without an achievement has no disadvantage (step 13a)

**Question:** many projects have no prize, grade or users. Does the choice still work?

**Measured:** we removed all achievements from the 14 invented people. The choice was still right in 28 of 28.

**Decision:** the field is optional, and an empty one is neutral.

### 6. Rules decide the ticks, AI only names a type (steps 5 and 6)

**Question:** who decides that homework or lecture notes are not ticked at the start?

**Measured:** when the AI decided, the result changed between runs. When it only named a type and a table decided, the result was the same in 6 of 6 runs.

**Decision:** types and a table. The AI also recognises repositories without code from the number of files per ending (23 of 24 right), so we keep no list of endings.

### 7. All four grouping hints stay (step 5)

**Question:** the program gives the AI four kinds of hints about which repositories belong together. Does each one help? We removed them one at a time. A run counts as right only if all groups of a developer are right.

| Hints given to the AI | 10 invented developers | Real profile |
|---|---|---|
| **All four** | 55 of 60 | 4 of 6 |
| None | 9 of 20 | 0 of 2 |
| All but `submodule` | 15 of 20 | 0 of 2 |
| All but `name_found` | 16 of 20 | 0 of 2 |
| All but `same_team` | 16 of 20 | 2 of 2 |
| All but `period` | 49 of 60 | 5 of 6 |

**Decision:** keep all four. `submodule` and `name_found` matter most. `same_team` and `period` help only together, when names and READMEs say little. We improved the prompt on these same cases, so new developers may give lower numbers. The user can always join and split.

### 8. Technologies are named together with the description (step 5)

**Question:** is the information in step 5 enough, or do we need the code? We expected 34 main technologies in 9 projects and ran each option three times, so 102 in total.

| Option | What the AI sees | Found | Names per run |
|---|---|---|---|
| **Step 5** | README, dependencies, file endings | 99 of 102 | about 80 |
| A separate call per project | the same | 100 of 102 | about 115 |
| A separate call per project | the same, and imports from the code | 102 of 102 | about 150, many small libraries |

**Decision:** step 5, because it needs no extra step. If it misses a technology that the job asks for, the project review finds it in the code (36 of 36 right answers in a test with three projects) and adds it to the skills list.

### 9. Skills are picked by number (step 13b)

**Question:** may the AI write the names of the skills?

**Measured:** when it could, it added a technology that only the posting names in 2 of 4 runs. When it picked numbers from a list, this happened in 0 of 6.

**Decision:** a numbered list, made by the program from what the user really has.

### 10. Requirements follow the posting's own list (step 10)

**Question:** why did the same posting give 26 requirements once and 20 the next time?

**Measured:** we compared the words chosen in repeated runs. With free choice 62% and 74% were the same for two real postings. When the AI follows the posting's own points, it was 94% for both. For a third, invented posting it stayed about the same (82% and 79%).

**Decision:** one point in the posting gives one requirement.

### 11. The CV text never mentions the job (step 15)

**Measured:** of 33 written texts, 17 mentioned the job itself, and 3 named a technology from the posting that the project does not have.

**Decision:** the text may not mention the job, and technologies are picked by number.

### 12. Language check only on request (step 16)

**Measured:** 33 texts written by AI had no spelling mistakes and 5 missing articles.

**Decision:** a button instead of an automatic step. It is most useful after the user's own edits.

## Product

### 13. GitHub sign-in is required

Nobody can open another person's profile, and GitHub allows 5,000 requests per hour instead of 60. So there is no field for typing a GitHub name.

Some commits are not linked to any account, because their e-mail is unknown to GitHub. We do not ask the user about them. They are rare: 25 of 2,003 commits in 48 random student repositories.

### 14. Certificates: first idea, not final

We found no experiment about certificates on CVs of junior developers. The closest research says that they help a little, mostly within their own field. The rule in step 13c is our own idea, and its ticket tests it.

### 15. Rewriting sees only one entry (step 18)

The rest of the CV is not sent. It is not needed, and the teachers asked us to send only the context of that section. We did not measure this. If texts repeat each other, we can add the other entries to the prompt.

### 16. Branches: `dev` and `main`

All tickets go to `dev`. `main` gets `dev` at the end of each milestone, so visitors and teachers always see a version that starts. The price is one extra merge per milestone, and issues do not close by themselves, because GitHub closes them only on the default branch.

### 17. Pydantic AI as the library for model calls

**Question:** how do we support several providers without writing everything ourselves? The course uses Pydantic for schemas and the provider libraries (`ollama`, `anthropic`, `openai`) in Python. For TypeScript it uses the Vercel AI SDK in week 4. It names LangChain and LangGraph as further options. Pydantic AI is not part of the course.

| What we need | Pydantic AI | LiteLLM |
|---|---|---|
| Anthropic, OpenAI, Gemini and Ollama with the same code | yes | yes |
| Answers checked by a Pydantic schema | yes | partly, we check them ourselves |
| An invalid answer goes back with the error, also for our own checks | yes | no, we would write it |
| Tool loop | yes | no, we would write it |
| Limits for requests and tool calls | yes | no, we would write it |
| Events while tools run, for live progress | yes | not found in its documentation |
| Tokens and cost | yes, the cost only when the price is known | yes |
| Tests without a real model | yes | not checked |

**Checked:** documentation of both in December 2026. In a small trial with version 2.85, typed output, tools and our own check of a quote worked with its test model. A small local model (`llama3.2`) answered without using the tools, and our check rejected the answer. This was one try, so ticket "Measuring tool and first model check" has to measure local models properly.

**Decision:** Pydantic AI, version 2. It fits FastAPI and Pydantic, which we already use. We still have to explain at the defence what it does for us: the tool loop, the retries and the limits.

**Not chosen:** The Vercel AI SDK offers similar functions, but only for TypeScript, so the backend could not stay in Python. LangChain is larger than we need. LiteLLM would leave the tool loop and the repeated tries to us.

### 18. The model is chosen per step

**Question:** one model for everything, or a model for each step?

**Decision:** per step. The steps are different: reading a CV needs exact extraction, a project review needs good use of tools, and writing needs good language. A cheap or local model may be enough for some of them. Each AI ticket measures at least three models on the cases of its step. We have not measured this yet; all earlier tests used one model.

## Open questions

| Question | Where it is decided |
|---|---|
| Which model for which step? | The ticket of each AI step, and ticket "Final measurement" |
| Does the certificate rule work? | Ticket "Choose certificates and courses" |
| Do we show an example profile in the demo? | Ticket "Prepare demo and presentation" |
| What does one CV cost, and how long does it take? | Ticket "First full run" |
