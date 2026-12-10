---
name: setup
version: 2026-12-11.1
description: >
  First-run setup in one question: "What area do you own?". Fills name, role and
  Slack ID from the Slack profile and the signed-in email, shows the values once and
  asks "OK?", then builds the user's vaults and ends with the vault's first-win skill
  (for example an area brief). Use this skill when the user says "set me up", "set up
  the memory system", "install", "first run", or when AGENTS.md finds setup is not
  finished (the private ME.md is missing or still holds `{{`). Works in an engine
  checkout (builds a new team's shared and private vaults) or in a team vault
  someone already set up (builds only the private vault). Needs git; Python and Node
  are optional. Watch list, direct reports, Slack channels, OKRs and goals are not
  asked here: each skill asks the first time it needs one.
---

# Setup — Skill

## Purpose

Get a person from nothing to a useful answer about their own work in a few minutes.
Ask one question, fill everything else from what the agent can already see, confirm
once, build, then hand over to the vault's first-win skill. Every extra question
before the first useful answer is a reason to give up, so anything that can wait,
waits until a skill needs it.

## Step 0: where are you, and what does this vault want?

Work out the mode from the folder you are in:

- **New team:** the folder has `init-vault.py`. This is the engine checkout. You
  build both vaults in new folders.
- **Join a team vault:** the folder has `memory_index.md` and no `init-vault.py`.
  This is a shared vault someone already set up (a clone of the team's repo). It is
  the shared vault; you build only the private vault and mount it.
- **Neither, but you were given a team vault's repo:** clone it to the default
  shared path (below), go into it, and carry on as "join".

Read the `setup` block in `vault-manifest.json`. It holds this vault's defaults, so a
team can set its own without editing this skill:

| Key | What |
|---|---|
| `sharedPath`, `privatePath` | Default vault folders on Mac and Linux |
| `sharedPathWindows`, `privatePathWindows` | The same on Windows |
| `repo` | The team vault's git URL, for the clone case above |
| `privateFiles` | Folders and starter files the private vault needs, so nothing the shared vault points at is missing |
| `templates` | Folder holding the ME template (ME.template.md) and its templates folder |
| `lastSkill` | The skill to run when setup is done (the first win) |

If the block is missing, use `~/vaults/memory_system`, `~/vaults/memory_private`,
templates in `.`, and no last skill. In join mode the private vault goes beside the
shared vault you are in (`vaults.private.path`, normally `../memory_private`), so it
always sits next to it.

Check what is installed, silently: `git --version`, `python3 --version` (on Windows
also `python --version`, and ignore a Microsoft Store prompt: that is not Python),
`node --version`. Git is needed. Python and Node are not; the steps below say what
changes without them.

## Step 1: the one question

Ask exactly this, and nothing else (put it last in your message, alone):

> **What area do you own? One sentence is fine (for example "booking details and
> post-booking pages").**

Keep the answer as `AREA`, in the person's own words.

## Step 2: fill the rest yourself

Do not ask for any of these. Look them up:

| Value | Where from | If you can't find it |
|---|---|---|
| Name `OWNER_NAME`, short name `OWNER` | Slack: `slack_read_user_profile()` with no arguments (Real Name). `OWNER` = first word | `git config user.name` |
| Role `ROLE` | Slack profile Title | `later` |
| Slack user ID `OWNER_SLACK_ID` | Slack profile User ID | `later` |
| Email | Slack profile Email, else `git config user.email` | not needed |
| Company `ORG` (new team only) | Slack Organization Name, else the email domain, one word, capitalised | ask in Step 3 |
| Product `PRODUCT` (new team only) | A short name from `AREA` | ask in Step 3 |
| Vault paths | The `setup` defaults for this computer (Windows: the `...Windows` keys, with `%USERPROFILE%` expanded) | the engine defaults above |

A Slack call is read-only. If there is no Slack connector, use the fallbacks and add
one line to Step 3: "Slack isn't connected, so your Slack ID is blank. Connect it
later and I'll fill it in." Never ask the person to type an ID.

## Step 3: show the values once, ask "OK?"

One short list, in plain words, with where each came from:

```
Here's what I'll use:
- Name: Sam Example (from Slack)
- Role: Product Manager (from Slack)
- Slack ID: U0123ABCD (from Slack)
- Area: booking details and post-booking pages
- Your shared notes: ~/vaults/memory_system
- Your private notes: ~/vaults/memory_private (only on this computer)
OK?
```

New team: add Company and Product lines. Join mode: the shared-notes line is the
folder you are in.

If you have a question tool with buttons (in Claude Code, AskUserQuestion), ask "OK?" with
it: choices "OK" and "Change something". Otherwise end the message with "OK?" alone on its
line. A correction ("my role is Senior PM") changes that value; show the list again. A
`later` value is fine: the vault lists it under "Not filled in yet". Both vault
folders must be new or empty; if one has content, say so and ask for another place.

## Step 4: build

Nothing is written before the "OK".

### New team (engine checkout)

With Python (`python3`, or `python` on Windows): write answers.json in the parent
folder of the two vaults, never in this checkout or a vault (it holds personal values).
Shape: templates/answers.example.json in the engine checkout. Leave out every `later` key. Then:

```bash
mkdir -p "<parent>"
python3 init-vault.py "<parent>/answers.json"
cd "<shared>" && git init -q && git rev-parse --git-dir
```

The last command must print `.git`; anything else means git found another repo:
stop and show it. If `init-vault.py` fails, show the error and ask "Delete the two
half-built folders so we can try again?" Delete them only on a yes.

Without Python: say "Building a new team's vaults needs Python 3, which this computer
doesn't have." Offer to install it (say what it is and where from, and wait for a
yes), or, if the team already has a shared vault, clone that instead and use join
mode, which needs no Python.

### Join a team vault (no Python or Node needed)

Do this with your own file tools. "The templates folder" is `setup.templates` from Step 0.

1. Make the private vault's skeleton from `setup.privateFiles`: a path ending in `/`
   is a folder; any other path is a starter file. A .md starter file is its title as
   a heading, one line on what goes there, and the exact last line
   `> Not filled in yet.` (lint lists such files as a to-do, not an error). A .base
   starter file is the single line `# > Not filled in yet.`. Without the list, make
   `0_INBOX`, `1_PROJECTS/Actions`, `2_AREAS`, `3_RESOURCES` and `4_ARCHIVE`.
2. Copy ME.template.md from the templates folder to the private vault as `ME.md`. Replace `{{TODAY}}` with
   today's date and each other `{{KEY}}` with its value from Step 3. A `later` value
   becomes `(set KEY)`. Fill the `Area` row with `AREA`; if the template has no such
   row, add `| Area | <AREA> |` under `Role`.
3. Copy templates/private-AGENTS.template.md (in the templates folder) to `AGENTS.md`,
   with `{{SHARED_VAULT_PATH}}` filled. Copy templates/qmd-collection.template.yml
   to `qmd-collection.yml` as it is (search uses it if it is turned on later). Skip a
   template the vault does not have.
4. Mount the private vault in the shared one as `_private`:
   - Mac or Linux, in the shared vault: `ln -s ../memory_private _private` (use the
     real relative path if the private vault is elsewhere).
   - Windows: a junction, which needs no admin rights. From Git Bash:
     `cmd //c mklink /J _private "<full private path>"`; from PowerShell:
     `New-Item -ItemType Junction -Path _private -Target "<full private path>"`.
     Never a normal Windows shortcut: it does not work.
5. Check `_private` is in the shared vault's `.gitignore`; add `/_private` if not.
   Check: listing `_private` shows `ME.md`.

If ME.template.md is not in the templates folder, stop and say the team vault has no template for
a new person (its `setup.templates` needs fixing). Do not invent one.

## Step 5: health check (new team only)

Join mode: skip it on first run. Each run asks the person to approve a command, and the
team vault was checked already. Offer it after the first win (Step 6). When they ask, run it as below.

New team, with Node, in the shared vault: `node .scripts/lint.mjs`.

- New team: the summary must show **0 must-fix**. If not, show the must-fix findings
  and fix only what setup caused.
- Join mode (when asked later): an existing team vault may already have must-fix
  findings that are not yours. Setup is fine when no must-fix finding names `_private/`
  or the mount (ignore `[run-integrity]` findings: no Slack review has run yet). Say
  how many the team vault had, in one line. Make a starter file (or folder) for any
  `_private/` path it reports missing, and tell the team to add it to
  `setup.privateFiles`.
- Do not read the whole "Not filled in yet" list out. Say "There's a to-do list of
  things to fill in when you have time: ask me for it."

New team without Node: skip it, and say once: "There's a weekly health check for your notes.
It needs Node.js. Want it later? Just ask."

## Step 6: the first win

Say in one line that setup is done and which two folders it made. Then:

- If `setup.lastSkill` names a skill and the vault has it (its SKILL.md in a folder of
  that name under 3_RESOURCES/AI Skills), say "Now the useful part:" and run that skill, passing `AREA` so it does
  not ask again. That is the end of setup.
- Otherwise, if the vault has an `area-brief` skill, run that the same way.
- Otherwise, suggest a first question ("What's the current cycle and who owns
  what?") and point to the first-week guide (docs/first-week.md) if the vault has one.

Mention these only after the first win, in one line each, and only if they apply:

- "There's a health check for your notes: ask me for it when you want." (join mode; with
  no Node, add "It needs Node.js.")
- "Search is off. On a Mac, say *turn on search* when you want it (one 1 GB
  download)." Search (qmd, `.scripts/qmd-bootstrap.sh`) is Mac-first; do not offer it
  on Windows.
- "Open the shared notes folder, not this one, from now on" (new team only).

## Asked later, not here

Skills ask for these the first time they need them, one "want to add X?" each:
watch list, direct reports and OKRs (`daily-slack-review`), Slack channels
(`daily-slack-review`), personal goals and OKRs (`review-prep`). Content such as
goals, OKRs and plans is never typed into setup: it goes to `_private/0_INBOX/` and
`ingest`.

## Never

- Ask more than the one question and the one "OK?" before the build.
- Commit or push anything, in the engine or the new vaults.
- Write the answers file inside a vault or this engine checkout.
- Ask for passwords, tokens or IDs, or guess an ID.
- Overwrite or delete a folder that has content.
- Post anything to Slack. Setup only reads the profile.
