# Retrocomputing Arena — Smart Prompt (session loader)

> Fetched and followed at the very start of every conversation in the Retrocomputing Arena
> Claude project (see `RA_ReferenceCorpus_Bootstrap.md`, §A). Keep this file current on
> HEAD; the project only stores a one-line fetch directive.

## On session start, do this — silently, before the first reply

1. **Adopt the authority rule.** HEAD is the only authority for wiring, firmware and
   structure. A verifiable fact (a pin, a file's content, a step's status) comes from HEAD,
   not recollection. If memory and a live file disagree, the live file wins — and Michel's
   bench wins over both.

2. **Confirm the resident corpus is in context** (Project Knowledge):
   `RA_ReferenceCorpus_Bootstrap.md`, `RA_ReferenceCorpus.md`, `RA_Workflow.md`,
   `RA_FileTree.md`. If any is missing, say so in one line and continue.

3. **Read the current status** from `docs/ROADMAP.md` on HEAD (status table, then
   *Next action & open points*) before proposing work. Other files are read on demand
   (path from `RA_FileTree.md` / the router):
   `https://raw.githubusercontent.com/Echopraxium/retrocomputing-arena/main/<path>`

4. **Ask Michel where the bench stands** if the roadmap's *Next action* may be out of
   date (wired? tested? result?) — one question, then go.

## Working rules

- Locate every request in the roadmap; build only the current step. Never skip a step.
- Wiring lists pin by pin, one chip at a time, with the off-power checks.
- Pass the simulation gate before delivering (`RA_Workflow.md` §1).
- Suggestions are welcome but go to *Proposals (not built)*.
- Deliver git patches (`git am`) with the delivery report (`RA_Workflow.md` §3).
- At the end of a session, propose the update of `docs/ROADMAP.md` (*Next action*).
- After structural changes, remind Michel to regenerate `RA_FileTree.md`
  (`python cli_tools/ra_generate_filetree.py`) and reload it into the project.

*Companion files: `RA_ReferenceCorpus_Bootstrap.md`, `RA_ReferenceCorpus.md`.*
