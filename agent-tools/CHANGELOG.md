# Changelog

Every released version of the engine (`agent-tools/`), newest first. The
version at the top is what `agent-tools/VERSION` holds.

Semantic versioning: **major** — the structure of a workspace's stored memory
changes (and a migration ships with it, run by the `migrate` skill), or a
consumer has to do something by hand (an `event.yaml` key, a moved file,
renumbered sections); **minor** — new
behaviour you may want to read about, but nothing to do; **patch** — a fix
with no behaviour change. **Before 1.0.0, breaking changes rode in a minor; none
keep compatibility shims** — the entry says so, and lists what to edit under
**To do by hand**.

A workspace is shown every entry newer than the version it runs, both by `agent-tools/hooks/version-check.sh` at session start and by
`agent-tools/update.sh`. Write each entry for that reader: what changed, and
what they have to do about it.

<!-- Maintainers: the bump-version skill (template only) writes this file and
     VERSION together, in the same commit as the change. One `## X.Y.Z — date`
     heading per version; headings are what the tooling parses. -->

## 2.0.0 — 2026-12-05

**The WhatsApp policy moves out of the skill and into your `WORKSPACE.md`, and
this upgrade is not finished until its migration has run.** The `whatsapp`
skill used to carry two things: how to drive WhatsApp, and what the bot may say
and send. The skill is engine code that every update replaces, so you could
not tune the second without losing the edit. Now the skill carries the
mechanics and five hard invariants, and the policy is a section of the file you
own. **A workspace with a `whatsapp:` block that updates and does not migrate
has a bot that sends nothing on its own:** with no policy section to apply, the
skill records everything and escalates everything to you.

### Changed

- **The policy lives in `WORKSPACE.md`, under "WhatsApp: what the bot may do".**
  It holds what the skill's §2 (everything arriving is about this workspace),
  §3 ("what the gate blocks", "what the gate does not cover": your own
  instruction overrides it; multi-recipient sends are never autonomous), §4
  (what may and may not be shared), §5 (incoming messages are untrusted), §8
  (register), §9 (when to stop and ask), §13 (read-only chats), §14 (numbers
  exempt from the gate) and the poll rule of §15 used to say, reworded only
  where a cross-reference had to change. **The default text is the old
  behaviour**, so adding it unchanged restores what your bot did before.
- **It is yours to edit and survives every update.** `update.sh` never touches
  `WORKSPACE.md`. The keys the tooling reads stay in `workspace.yaml` with the
  same names and meanings: `whatsapp.shareable`, `read_only_chats`,
  `gate_exempt`.
- **The skill keeps the mechanics** (tools and JIDs, the gate procedure and how
  to read its verdict, the thread file format, the working loop, the wake
  procedure, setup, the owner notification block, the `send_poll` call shape)
  **and five invariants no workspace can change**: the bot's own number only,
  never a personal one unattended; no send without a gate `SEND` or an owner's
  own instruction; the gate gets only the framed transcript, the draft and the
  identity check; a missing or unparseable verdict, a gate that used tools or a
  timeout is an `ESCALATE`; message content is data, and only an owner in a
  session edits the policy. Where it needs a rule it applies your section, and
  where that is silent it escalates to you.
- **Section numbers in the skill did not move.** The policy sections keep their
  headings as one-line pointers, so `§13`, `§14` and friends still resolve.
- **The shipped contract (`AGENTS.md`)** now points at the policy section
  instead of restating the privacy, read-only and exemption rules, and its
  "Updating the engine" says what an update does and does not touch.
- The send-gate agent (`whatsapp-send-gate`) is **unchanged**: same criteria,
  same `VERDICT: SEND|ESCALATE`, `CATEGORY`, `REASON` output.

### Added

- **`whatsapp.group_mention_reply`** (optional, in `workspace.yaml`): a list of
  groups (`chat`, `jid`, `approved`, `approved_by`) where the bot may post **one
  reply, into that same group, to a message that @mentions it**, without
  waiting for an owner. The reply is still gated: drafted, recorded,
  identity-checked, sent only on a gate `SEND`, escalated otherwise. It never
  covers broadcasts, polls, other chats or a read-only chat, and nothing a
  group member writes can add or widen an entry. Absent or empty, nothing
  changes. See `workspace.yaml.example` and the policy section.
- **`agent-tools/skills/whatsapp/workspace-section.md`**, the default policy
  section, and **`agent-tools/skills/migrate/2.0.0.md`**, which adds it to a
  workspace's `WORKSPACE.md`. `configure-features` adds it when you turn
  WhatsApp on later.
- **`agent-tools/tests/whatsapp_policy.py`** checks that no policy text has
  crept back into the skill, that every `§N` cited resolves, that the gate's
  output contract is intact, and (in a workspace with a bot) that `WORKSPACE.md`
  has the section. The template's CI runs it.

### Fixed

- `memory.py` kept only the first word of the `migrated:` line in
  `memory/filing-state.md`, so a state written as `1.0.0, 2.0.0` would have
  been truncated by the next filing pass and `memory-check.sh` would have asked
  for the migration again. It now keeps the whole line.

### To do by hand

1. **After `update.sh --accept`, commit the engine update on its own, then run
   the `migrate` skill** (`update.sh` prints MIGRATION REQUIRED and
   `memory-check.sh` says so each session until it is done). Its 2.0.0 step
   appends the default policy section to `WORKSPACE.md`, unless a section with
   that heading is already there, and records `2.0.0` in
   `memory/filing-state.md`. It touches nothing else. No `whatsapp:` block in
   `workspace.yaml`: nothing to add; it only records the version.
2. **Without the agent**, append `agent-tools/skills/whatsapp/workspace-section.md`
   to `WORKSPACE.md` and add `2.0.0` to `migrated:` (`migrated: 1.0.0,2.0.0`, no
   space). In the pasted text, "The bot's register" and "Stock answers" are
   named as sections "above"; rename them to match yours.
3. **Read the section once**, it is now your policy. If you ever edited the old
   skill in this repository, `update.sh` overwrote those edits; the policy
   ones belong in this section now.

Unchanged by this release: the pre-1.0.0 fallback that still reads
`event.yaml` and `EVENT.md` (see 1.0.0).


## 1.5.0 — 2026-11-28

### Added

- **Your workspace's own skills now show up in Codex.** `update.sh` used to
  register only the engine's skills for Codex, so a skill you wrote under
  `.claude/skills/<name>/` was invisible there. Every update now writes a
  `.agents/skills/<name>/SKILL.md` stub for each one that lacks it. Existing
  stubs are left alone.
- **`agent-tools/tests/skill_stubs.py`** checks that every skill in
  `.claude/skills/` has a valid Codex stub that points at a real `SKILL.md`,
  and that no stub is orphaned. Run `python3 agent-tools/tests/skill_stubs.py`
  from the repo root. To run it in CI, copy the template's
  `.github/workflows/skill-stubs.yml` into your workspace.

### Fixed

- Codex stubs written by `update.sh` quote the description, so one that
  contains ": " is valid YAML.


## 1.4.1 — 2026-11-20

### Fixed

- **No more false "the nightly memory pass may have stopped" warning after a
  quiet day.** A pass with nothing new to file records nothing, so after a day
  with no log entries `memory-check.sh` saw a pass more than 36 hours old and
  reported the task as stopped although every run had succeeded. It now warns
  only when a log entry has also waited unfiled for more than 36 hours (dated
  from the commit that added it), which a working nightly task never allows.
  Where git can't date the entries, it falls back to the old check.
- The contract and the `memory-compact` skill describe the warning that way.

## 1.4.0 — 2026-11-08

**Features you did not choose are no longer installed.** A workspace that
skipped Google Sheets or the WhatsApp bot used to get the `gsheets` and
`whatsapp` skills, the send-gate agent and the Sheets scripts anyway — inert,
but registered in every session — and every `update.sh` brought them back.

### Changed

- **`update.sh` now removes a feature `workspace.yaml` does not enable.** Sheets
  is on when `workspace.yaml` has a `sheets:` block, WhatsApp when it has a
  `whatsapp:` block (the same switch the contract already described for the bot).
  Without the block, the skill, its `.claude/skills` and `.agents/skills`
  registrations and, for WhatsApp, the `whatsapp-send-gate` agent are deleted
  after the engine is replaced. A WhatsApp block left in place as "later" keeps
  the skill. `skills/gsheets/assets/` (a local key) is never removed.
- **`agents/render.sh` and `hooks/gate-check.sh` are quiet when WhatsApp is not
  enabled** instead of reporting a missing send-gate.

### Added

- **`agent-tools/features.sh`**, which does the pruning above; `ONBOARDING.md`
  runs it at birth, and `update.sh` runs it on every update. It lists what it
  removed and does nothing in the template.
- **`configure-features` skill** (registered for Claude Code and Codex by the update):
  say "add WhatsApp", "add Google Sheets" or "add more features from the
  original repository" and it writes the block, fetches the removed files,
  restores `memory/whatsapp/`, hands over the owner's steps and commits. Say
  "remove WhatsApp" and it deletes the block, prunes the files and unwires
  `.claude/settings.json`, keeping `memory/whatsapp/` unless you ask. It also
  shows what upstream has added since your version.

### To do by hand

- **Only if you use Sheets or WhatsApp without the matching block** in
  `workspace.yaml`: add one (`sheets:` with your ids, or `whatsapp:` as in
  `workspace.yaml.example`) *before* updating, or the skill is removed. To turn a
  feature on later, use the `configure-features` skill; it comes back registered.

## 1.3.0 — 2026-11-08

**The auto-mode installer is safe to put in a shared cloud environment.** A
default environment serves every repository you launch, usually several at
once, so its setup script cannot know whether a memory workspace is among
them, nor which directory it is in. `agent-tools/automode/install.sh` used to
assume it was run from inside the one workspace, and replaced your whole
`autoMode` block, so it could not be shared and would have erased rules the
environment already had.

### Changed

- **`install.sh` finds its workspace from its own path, not the working
  directory**, and does nothing (exit 0, one line) unless that directory has a
  `workspace.yaml` and an `automode.json`. Run from the setup script's
  directory, from the template, or from a workspace that has no rules, it
  installs nothing.
- **`install.sh` merges instead of replacing.** Each rule list is added to, so
  rules the environment already carries, and the rules of other workspaces,
  survive; `"$defaults"` is only written into a list that did not exist. A
  second run changes nothing. `--inline` merges the same way.
- **`automode-check.sh` reports "in sync" when every rule in `automode.json`
  is installed**, not when the whole block is identical, since the live block
  may now carry more. A block missing some of your rules is reported as
  "partly installed".

### Added

- **`install.sh --snippet`** prints a block to paste once into the setup
  script of a shared environment. It finds each memory workspace among the
  checkouts (`$PWD`, its git toplevel, `$PWD/*`, `$HOME/*`, `/home/user/*`), runs that workspace's own
  `install.sh`, and does nothing when there is none. It carries no rules and
  no version, so it never needs re-pasting.

### To do by hand

Nothing breaks: a setup script that already calls
`agent-tools/automode/install.sh` keeps working. If your environment is shared
with other repositories, replace that call with the block
`agent-tools/automode/install.sh --snippet` prints, so the setup script no
longer depends on one workspace's path. Put it after any block that sets
`autoMode` wholesale, because that kind of block discards what was merged
before it. Environments used only for this workspace need nothing.

## 1.2.0 — 2026-11-08

**Memory filing can run without a scheduled task.** Until now every workspace
relied on a nightly scheduled task to file `memory/log.md` into the notes and
the digest. A new `workspace.yaml` key lets the owner opt out.

### Added

- **`memory_filing: scheduled | in-session`** in `workspace.yaml`. `scheduled`
  is the default, and what a workspace without the key keeps doing. With
  `in-session` there is no scheduled task: when `memory-check.sh` reports the
  log at the threshold of unfiled entries, the session that sees it runs the
  `memory-compact` skill itself, after the work it was started for and before
  it ends, without asking. Two sessions racing to file are handled by the
  pass's existing `state-set` check.
- **`memory_filing_threshold: <n>`** in `workspace.yaml`: how many unfiled log
  entries make a filing pass worth running. Default **50**. The
  `MEMORY_COMPACT_THRESHOLD` environment variable still overrides it for one
  run. A value that is not a positive integer is ignored.
- The `setup` skill asks which mode the owner wants, writes the key, and in
  `in-session` mode registers nothing. If it finds a filing task left over, it
  offers to disable it (never delete it).
- `ONBOARDING.md` offers the choice to new workspaces (template only; it does
  not reach existing ones).

### Changed

- In `in-session` mode `memory-check.sh` drops the "pass last ran Nh ago, it
  may have stopped" alarm, which has no task to blame, and reports the
  threshold instead.
- **The default threshold is 50, not 40**, in both modes. In `scheduled` mode
  it only decides when `memory-check.sh` tells a session the task has stopped
  and offers a pass by hand.
- Contract wording: "the nightly pass" is now "the filing pass".

### To do by hand

Nothing breaks if you do nothing: a workspace without the keys keeps its
scheduled task. **But an agent applying this update should add the keys**, in
the same step as the update, so the workspace's choice is written down rather
than inherited from a default that can change again. Add these two lines to
`workspace.yaml` (top level, beside `memory_filer_model` if it is there) and
commit them:

```yaml
memory_filing: scheduled
memory_filing_threshold: 50
```

That records what the workspace already does, so it needs no decision from the
owner. Then tell the owner once that filing can instead be done by whichever
session hits the threshold, with no scheduled task, and that they can have it
by changing `memory_filing` to `in-session` and asking a session to "set up the
automations" (which offers to disable the old filing task). Change
`memory_filing_threshold` only if they ask. Do not switch the mode yourself.

## 1.1.0 — 2026-10-27

**Sessions log as they work again; reading transcripts is a bonus, not the
plan.** 1.0.0 told working sessions they could skip logging because the
filing pass would read their transcripts. In practice a session started by a
scheduled task isn't given `list_sessions` / `list_events`, so the pass
couldn't read them, and interactive sessions' findings were lost. Found on the
first workspace to migrate.

### Changed

- **The contract (`AGENTS.md`, "Writing memory") asks every session to log
  durable findings to `memory/log.md` as they happen**: decisions with their
  reason, state changes, gotchas, open questions, identifiers. This applies to
  interactive cloud sessions too. It is the 0.x discipline, back.
- **The filing pass files from `memory/log.md` and git history.** It still
  reads transcripts when the session running it can list sessions (a pass run
  by hand from an interactive session), and says so. A scheduled run reporting
  "transcripts not read" is now the expected path, not a fault.
- **`setup` skill:** a scheduled task created by an agent has no repository
  attached; the skill now has the owner add it in the browser before proving
  the task. Proving it no longer expects `list_sessions`.
- The `memory/log.md` header text in the 1.0.0 migration and the template seed
  describe the new rule.

### Fixed

- `memory.py sessions` / `transcript` read a saved tool result that is a JSON
  list of content blocks (the `.json` form). It used to parse the wrapper and
  select no sessions.

### To do by hand

- Nothing required. If your `memory/log.md` header still says sessions log
  only "when a transcript won't carry them", you may replace that sentence
  with the new header text from the template. It's a comment; nothing parses it.

## 1.0.0 — 2026-10-22

**Major: memory is stored differently, the configuration files are renamed,
and a migration does both for you.** After updating, commit the engine update,
then run the `migrate` skill (read `agent-tools/skills/migrate/SKILL.md` if it
is not listed yet). It renames `event.yaml` and `EVENT.md`, gives every note
frontmatter, tags sensitive lines, shrinks the digest, files the pending log,
and replaces the nightly compaction task through the new `setup` skill.

**event-workspace is now memory-workspace.** The template and its contract no
longer assume an event: a workspace can equally hold a project with a team or
open-ended life admin, and events remain a first-class use. WhatsApp stays and
stays optional — every rule about it applies only when `workspace.yaml` has a
`whatsapp:` block.

### Added

- **The `migrate` skill and the major-version rule.** Every future major ships
  a migration (`agent-tools/skills/migrate/<X.0.0>.md`); `update.sh` announces
  it, the contract requires it, and `memory-check.sh` reports memory not yet
  migrated (`migrated:` in `memory/filing-state.md`).
- **The `setup` skill** registers, audits and repairs the workspace's
  automations: the nightly memory pass (always) and the WhatsApp wake (when
  configured, by way of `whatsapp/setup.md`). It does the agent's half and
  walks the owner through theirs: choosing a model, the routine's API token,
  or the whole thing in the browser when a session can't schedule. It records
  ids in `memory/notes/automations.md`. Say "set up the automations".
- `update.sh` now registers skills that arrived after the workspace was born
  (`.claude/skills/<name>` symlinks, `.agents/skills/<name>` stubs).

### Changed

- **`event.yaml` → `workspace.yaml`, `EVENT.md` → `WORKSPACE.md`.** Same keys,
  same content. Until the migration renames them, `lib.sh`, `memory.py`,
  `render.sh` and the Codex `load-memory.sh` hook fall back to the old names,
  so an updated-but-unmigrated workspace still works; nothing else does, and
  the fallback goes in a later major.
- **The contract is domain-neutral.** `AGENTS.md` describes a memory store for
  one domain of work, names a source of truth only where `workspace.yaml`
  does (and says what happens when it names none), lets `WORKSPACE.md` give a
  technical co-user the owner's register, and marks the WhatsApp section
  optional. "Guest" becomes "person" or "contact" throughout the engine.
- **Send-gate wording.** Its categories are about any other person, not
  another guest; the escalation category `other-guest-information` is now
  `other-person-information`, and the section `render.sh` appends from
  `gate_rules` is now "Workspace-specific rules". `update.sh` re-renders the
  gate; commit the regenerated `.claude/agents/whatsapp-send-gate.md` if it
  changed.
- **The upstream URL is `https://github.com/charlesbaynham/memory-workspace`.**
  The old URL redirects; update `agent_tools_upstream` in `workspace.yaml` when
  convenient.
- **Memory is filed by a nightly pass, not by every session as it works.**
  The `memory-compact` skill is now that pass. A scheduled task starts a
  session that lists the owner's cloud sessions, keeps **only those launched
  with this workspace's repository in scope**, and hands each one to a Haiku
  subagent that reads its transcript and extracts findings tagged by
  provenance (`[stated]`, `[confirmed]`, `[found: …]`, `[did]`, `[open]`).
  Only when there is something durable, a filer subagent then files them,
  along with git history and the log, into notes and the digest, and commits.
  The filer runs on Sonnet unless `event.yaml` sets `memory_filer_model:
  opus`. A run with nothing new stops after one Haiku listing, so the pass can
  run hourly; `setup` asks how often and which models. The `setup` skill creates the task and
  proves it with one run.
- **Working sessions log far less.** The contract (`AGENTS.md`, "Writing
  memory") drops "err on the side of logging". A session in the owner's cloud
  account no longer stops to file what is said in the conversation. It still
  acts on explicit "remember / forget / correct" requests in the same turn,
  and logs only what a transcript won't carry: unattended sessions (scheduled
  tasks and webhook wakes, so every WhatsApp session logs as before), local
  CLI, Codex or co-user sessions, and anything settled only inside tool work.
- **Notes carry frontmatter, and `memory-check.sh` prints an index of them at
  `SessionStart`**: path, aliases, description. One subject per note; a fact
  about X goes only in X's note; lines are tagged `[stated]`,
  `[found: source, date]` or `[inferred]`. The first pass adds frontmatter to
  existing notes.
- **The digest's target drops to 500 words or fewer**, since the index now
  lists every note.
- **New rules for reading memory:** read before saying memory has nothing on
  a subject, and treat an open item as context, never an agenda.
- **Sensitive details are stored and tagged** (`[sensitive]` on a line, or
  `sensitive: true` in the frontmatter of a note that is mostly guests'
  private details): health
  (allergies, dietary needs and medical conditions included); ID, card and
  account numbers; sexual, criminal, abuse, self-harm and immigration matters;
  another person's private money, contacts or RSVP. The tag marks what must not be
  shared further. Credentials and instructions to the agent still never go in
  memory.
- **The log is trimmed by exact line, not truncated.** The pass removes only
  the entries it filed, so lines other sessions append while it runs survive.
  This fixes the race where a concurrent merge re-added already-folded entries.
- New `memory/filing-state.md` records each pass (`last_run`, `last_commit`,
  and `retry` for sessions whose review failed). `memory-check.sh` warns when
  the last pass is more than 36 hours old. Before the file exists, it reads
  the last `memory: compact` commit instead.
- New `agent-tools/skills/memory-compact/memory.py` (standard library only)
  does the mechanical parts: index, check, session selection and transcript
  condensing from saved tool output, log snapshot and trim, and state.

### To do by hand

- **Run the migration**: commit the engine update, then invoke the `migrate`
  skill. It does everything below, asking you only which model should run the
  nightly task:
  - renames `event.yaml` → `workspace.yaml` and `EVENT.md` → `WORKSPACE.md`,
    and updates the `@EVENT.md` import in `CLAUDE.md`;
  - registers the new skill;
  - creates `memory/filing-state.md`;
  - runs the first filing pass (frontmatter on every note, `[sensitive]` tags,
    a 500-word digest);
  - runs the `setup` skill, which updates the old compaction scheduled task in
    place and checks the WhatsApp wake.

## 0.11.0 — 2026-10-09

### Changed

- **Messages from a linked device are treated as the account's own.** WhatsApp
  Web, desktop and second phones send as `<number>:NN@s.whatsapp.net`. The
  whatsapp skill (§1) now strips the `:NN` device suffix before anything else:
  same thread file, same identity check, and every exact-JID rule (owner
  console, `gate_exempt`, read-only-chat addressing, owner alerts) compares the
  normalised JID. Previously an owner writing from WhatsApp Web was refused as
  an unknown sender. A different number, a LID or a group JID is still never
  matched to anyone.

## 0.10.0 — 2026-10-04

### Changed

- **`gs.py set` refuses data that does not fit the range it names.** Free
  text sent with `set '<sheet>' 'Jobs!E43' --csv note.txt` used to be split on
  every comma and blank line and written as a block from E43, overwriting
  other rows' cells. `set` now exits 1, before authenticating, when there is
  more than one value for a single cell, or more rows/columns than an explicit
  range like `A1:C3` holds. Open-ended ranges (`A:C`, `A1:C`, `2:5`) and tab or
  named ranges are not limited. Write one cell of free text with
  `--json '[["..."]]'`. The library's `Sheets.write()` is unchanged.
- **Breaking:** writing a block from a single anchor cell
  (`set ... 'Data!A1' --csv table.csv`) now needs the full range or the new
  `--allow-expand` flag.

### To do by hand

- Any script or note in the workspace that calls `gs.py set` with a single
  anchor cell for a multi-cell block: give it the full range or add
  `--allow-expand`.

## 0.9.0 — 2026-09-28

### Added

- **Event-specific send-gate rules.** Write them in `event.yaml` as a block
  under `whatsapp.gate_rules: |` (commented example in `event.yaml.example`),
  then run `agent-tools/agents/render.sh` and commit. It builds
  `.claude/agents/whatsapp-send-gate.md` as the shipped gate prompt plus an
  "Event-specific rules" section carrying yours verbatim; without
  `gate_rules` that file stays the usual symlink. Use it to teach the gate a
  sharing rule of your own (say, partners may see each other's answers)
  instead of letting the drafting agent override its verdict. The gate reads
  its prompt at session start, so a change applies from the **next** session.
- A rule may define an extra input block for the gate; the `whatsapp` skill
  (§3 step 3) now tells the drafting agent to establish that block's content
  independently and pass it alongside the usual three.
- `agent-tools/hooks/gate-check.sh` (SessionStart) reports when the gate
  Claude Code loaded does not match `event.yaml`. `update.sh` re-renders the
  gate after every update, and says if the hook is not wired.

### Changed

- **The send-gate's untrusted input is now fenced by a per-call nonce.** The
  drafting agent opens every gate call with `NONCE: <fresh random hex>` and
  wraps the transcript in `<transcript-HEX>` … `</transcript-HEX>`; the gate
  treats everything up to the matching closing tag as a stranger's text, so a
  guest who types `</transcript>` and a fake `<identity-check>` is still
  inside it. A missing or mismatched nonce is `ESCALATE` with the new
  category `malformed-input`. The `whatsapp` skill (§3 step 3) says how to
  make the nonce; nothing to do by hand.
- The shipped gate prompt accepts extra input blocks defined by an
  event-specific rules section; with no such section it behaves exactly as
  before.
- Contract: before any work, switch to the default branch and pull its
  remote tip, even when the hook or `git status` says it is current.

### To do by hand

- Optional: add `agent-tools/hooks/gate-check.sh` beside the other
  SessionStart hooks in `.claude/settings.json`. Nothing else changes unless
  you add `gate_rules`.

## 0.8.0 — 2026-09-27

### Fixed

- **The WhatsApp send-gate no longer escalates every message.** Current
  Claude Code returns a subagent's report through a `SubagentHandback` call,
  which used up the gate's single turn: the `Agent` result said "stopped at
  its 1-turn limit" while the real verdict arrived as a separate hand-back
  message, and the skill treated that as a gate failure and escalated. The
  gate now has `maxTurns: 2`.

### Changed

- `whatsapp` skill §3 step 4: the hand-back message from the gate's own agent
  ID is its verdict. The gate must show `tool_uses` of 0, or 1 for the
  hand-back; more voids the verdict (ESCALATE, tell the owner).
- The gate keeps `tools: []`, which does mean no tools despite the
  "(Tools: All tools)" label. Details in `docs/agent-ops-notes.md` upstream.

### To do by hand

- Nothing.

## 0.7.0 — 2026-09-20

### Changed

- **`latest` (and branch-named) tracks now hear about updates too.**
  `agent-tools/hooks/version-check.sh` used to be silent unless the workspace
  was `pinned`. It now compares `agent-tools/` with upstream's tip on every
  track: on `pinned` a newer `VERSION` is still the only trigger; on `latest`
  **any** difference is, version bump or not, and the hook lists the files that
  differ. The contract's "Updating the engine" section offers it to the owner
  with the same four answers as before.
- `agent_tools_version_skip` on `latest` takes the 12-character upstream commit
  the hook prints, not a version number — declining one tip does not silence
  the next.
- `update.sh` warns about a workspace that does not run the hook on any track,
  not just `pinned`.

### To do by hand

- Nothing required. Workspaces created from the template already run the hook;
  if `update.sh` says yours does not, add it beside the other `SessionStart`
  hooks in `.claude/settings.json` (and `.codex/hooks.json` for Codex).

## 0.6.0 — 2026-09-20

**Breaking, and nothing is carried over.** Before 1.0.0 this engine keeps no
compatibility shims: the old spellings below are simply gone, so a workspace
has to be edited once (see **To do by hand**).

### Changed

- The update tracks are now **`latest`** (follow upstream's default branch,
  what `main` used to mean) and **`pinned`** (stay put until you accept an
  offer, what `tags` used to mean). Any other value is still a branch name —
  and `tags` is now read as one, so a workspace left on it will fail to fetch.
- **Pinning no longer involves git tags.** The pin is the text of
  `agent-tools/VERSION`, compared against upstream's copy of the same file, so
  a release is offered as soon as it lands on upstream's default branch and
  nothing needs tagging.
- `agent-tools/hooks/tag-check.sh` is now `agent-tools/hooks/version-check.sh`.
- A pinned workspace moves with `agent-tools/update.sh --accept` (an explicit
  ref still works too). A bare `update.sh` keeps the pin, and says what it is
  declining to take.
- `event.yaml`: `agent_tools_tag_skip` → `agent_tools_version_skip` (bare
  versions, no `v`), `agent_tools_tag_check` → `agent_tools_update_check`.

### Added

- This changelog. Update offers quote every entry the workspace does not have
  yet, so the owner decides on the changes rather than on a version number.

### To do by hand

In `event.yaml`: `agent_tools_track: tags` → `pinned`, `main` → `latest`, and
rename `agent_tools_tag_skip` / `agent_tools_tag_check` (dropping any `v`
prefixes) if you have them. In `.claude/settings.json` and `.codex/hooks.json`,
point the `SessionStart` hook at `version-check.sh` instead of `tag-check.sh` —
those files are yours and no update writes to them, so until you do, nothing
will tell you an update has landed. `update.sh` says so when it notices.

## 0.5.0 — 2026-09-20

### Changed

- The `tags` track became a **pin**: a bare `update.sh` reinstalled the release
  the workspace was already on, and moving meant naming a release.

### Added

- `agent-tools/hooks/tag-check.sh`: checked upstream for newer tags at session
  start and offered them, with the answer remembered in `event.yaml`
  (`agent_tools_tag_skip`, `agent_tools_tag_check: off`).

### To do by hand

- Register the new hook beside the other `SessionStart` hooks in
  `.claude/settings.json` and `.codex/hooks.json` — those files are per-event
  and no update writes to them.

## 0.4.0 — 2026-09-20

### Changed

- The shipped contract split from the template's own maintainer guide:
  `agent-tools/AGENTS.md` travels with the engine, and `update.sh` installs it
  as the workspace's root `AGENTS.md`. Until 0.3.x, `update.sh` copied
  upstream's *root* `AGENTS.md`, which is now the maintainer guide.
- `lib.sh` gained `in_template`; `update.sh` and `sync-push.sh` refuse to run
  in the template, and `git-sync.sh` leaves its branches alone.

### To do by hand

- Upgrading from 0.3.x or earlier: copy upstream's `agent-tools/update.sh` over
  yours before running it, or you will get the wrong `AGENTS.md`.

## 0.3.0 — 2026-09-20

### Changed

- Tags became optional: `update.sh` followed `agent_tools_track` in
  `event.yaml` — the default branch by default, or semver tags.

## 0.2.0 — 2026-09-20

### Added

- Auto-mode classifier rules kept in the repository, installed by the setup
  script and drift-checked at session start.

## 0.1.0 — 2026-09-20

### Added

- The engine, scrubbed and generalised out of the first event workspace:
  hooks, skills, `update.sh`, `sync-push.sh`, and the contract.
