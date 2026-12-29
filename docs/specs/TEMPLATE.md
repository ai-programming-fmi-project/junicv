# T00 Name of the ticket

| | |
|---|---|
| **Issue** | link |
| **Branch** | `t00-short-name` |
| **Steps** | numbers in `docs/process.md` |
| **Needs** | tickets that are already merged |
| **Author** | name |
| **Status** | draft, ready or implemented |

*For the author: text in italics is a hint and is deleted. Keep all sections and their numbers. If one is not needed, write "Not needed" and why. The agent that implements this spec knows only this repository, not your conversations.*

## 1. Goal

*What can the user or the team do afterwards that was not possible before? Two or three sentences.*

## 2. Starting point

*What exists already and has to be used or extended: files, functions, tables, contracts, with exact paths. What must not be changed? Check every path before you write it.*

| Path | What it is | Use, extend or do not change |
|---|---|---|
| | | |

**Needed to run it:** *services, names of settings in `.env`, test data*

## 3. Scope

**Included:**

**Not included:** *what a reader could expect here, with the ticket where it belongs*

## 4. Contracts

*Exact names, types and optional fields: Pydantic models, tables, API paths with status codes, tool arguments, events. Mark each one as new or changed. Add one short, invented example of input and output.*

## 5. Rules

*Everything that must always be true. One rule is one sentence that can be tested. Copy the rules that apply from `docs/process.md` with their step number. If you need a rule that is not there, add it there first.*

- **R1** (step 0): 
- **R2** (step 0): 

## 6. AI call

| | |
|---|---|
| Task of the model | |
| Input | *each block, and which ones are text from outside* |
| Output schema | *name from section 4* |
| Tools and limits | |
| Own checks | *each check, and the error that goes back to the model* |
| Setting for the model | *name of the setting, and the default if already measured* |

## 7. Screen

| State | What the user sees | What the user can do |
|---|---|---|
| Empty | | |
| Loading | | |
| Partly ready | | |
| Error | | |
| Finished | | |

## 8. Errors

| Situation | What the program does | What the user sees |
|---|---|---|
| | | |

## 9. Tests

**Without a model**

| Crucial process | Test |
|---|---|
| | |

**With a model** *(cases for `spec.yaml`)*

| Case | Expected property | Runs | Required share |
|---|---|---|---|
| | | | |

**Limit for the cost of all test runs:**

## 10. Phases

*As many phases as the work needs. Each phase has one clear result, leaves the project working and can be checked alone. Order them so that a mistake is found early, usually: contracts, rules in code, AI call, API, screen. A new session can continue at the first box that is not ticked.*

### Phase 1: name

**Result:**

**Files:** *new or changed*

- [ ] 
- [ ] Tests for 

**Check:** *exact command and the expected output*

## 11. Acceptance

*All criteria from the issue, each with the way to check it. Mark what only a person can check, for example how a screen looks.*

| Done | Criterion | Checked by |
|---|---|---|
| [ ] | | *test, command or person* |

## 12. Decisions

*Questions that came up while writing this spec, with the answer. No question is open when the status is "ready".*

| Question | Answer | Why |
|---|---|---|
| | | |

## 13. Deviations

*Filled in during the implementation. If there are none, write "None".*

| Section or rule | What was done instead | Why | Approved by |
|---|---|---|---|
| | | | *name, or "small"* |

**Not checked:** *what could not be checked, and why*

**For the next tickets:** *what others need to know*

---

## Checklist before the status is "ready"

- [ ] All paths, names and settings in section 2 exist.
- [ ] Every criterion of the issue is in section 11.
- [ ] Nothing contradicts `docs/process.md`, and nothing in it is missing for this ticket.
- [ ] Every rule in section 5 can be true or false. Section 9 has a test for every crucial process, or says why none is needed.
- [ ] Every error in section 8 has an answer for the user.
- [ ] Every phase has a check that can be run.
- [ ] There are no open questions and no words like "maybe", "etc." or "as needed".
