# GWZ Migration Verification

Recorded: 2026-10-10. Status: local workspace created and verified; transition
committed locally at `04ea776`, not published. This record is relative to the
workspace root. Verification sections below describe the original migration.

## Scope

- Copy the complete existing development checkout using macOS `cp -ac` on APFS.
- Keep the original checkout unchanged as the recovery source.
- Preserve the root Git history and its existing remote configuration.
- Replace member Git metadata files with self-contained `.git` directories.
- Remove root Gitlink entries and `.gitmodules`, without deleting member files.
- Initialize GWZ and register sixteen top-level repositories.
- Rebuild path-dependent Python environments without changing application code.

## Original Migration Members

`RustPythonParser`, `astichi`, `grip-core`, `grip-lab`, `grip-py`,
`grip-py-demo`, `grip-pyrolyze`, `grip-pyrolyze-examples`, `grip-react`,
`grip-react-demo`, `grip-vue`, `grip-vue-demo`, `huggy`, `pyrolyze`,
`yidl`, and `yidl-lifecycle`.

The nested `yidl/scratch/ex2_data` repository was also preserved and checked.
It remains inside the YIDL member; it is not an additional GWZ member.
Existing uncommitted work in all members remains uncommitted.

## Subsequent Inventory Changes

On 2026-10-10, Huggy was removed from the active workspace at the user's request
using `gwz repo detach huggy`. The workspace now has fifteen active members.
Its checkout, including uncommitted `pyproject.toml` and `uv.lock` changes,
was moved to ignored `scratch/removed-repositories/huggy/` for recovery.
Huggy's paths were removed from the root Python environment and local editor
configuration. Its original checkout remains unchanged. The sixteen-member
counts below describe the completed migration verification, before this removal.

## Verification

Before conversion, a filesystem inventory and SHA-256 comparison checked
103,496 entries, including tracked, untracked, ignored, and Git metadata files.
The only content exception was an editor-added `branch.main.vscode-merge-base`
cache entry in `RustPythonParser/.git/config`. The remaining Git configuration
matched; the cache entry was retained rather than silently reverted.

Git checks covered eighteen repositories: the root, sixteen members, and the
nested scratch repository. Checks compared HEAD, branch attachment, all refs,
remote URLs, staged entries, index flags, binary staged and unstaged diffs, and
untracked status. Member checks were repeated after conversion. Git index stat
caches may refresh in the editor; staged entries and flags, rather than raw
index-file bytes, are the post-conversion invariant.

The root index intentionally replaces thirteen Gitlinks and `.gitmodules`
with GWZ metadata. These staged deletions do not delete member directories.
GWZ also staged its bootstrap and configuration files. Root README and ignore
rules were updated for the new layout. Previously unfinished root work was
not committed or discarded.

The root Python 3.12 environment and the four project environments were rebuilt
from their previous installed dependency versions. Editable paths now point at
this workspace. The root environment additionally installs Pyrolyze and YIDL
lifecycle. The editor environment and default interpreter were updated locally.
Isolated import checks confirmed that Astichi, YIDL, YIDL lifecycle, Pyrolyze,
and Astichi's native extension load from this workspace.
The root environment also selects the working Rust GWZ CLI ahead of the stale
global Python launcher when activated.

The original checkout was rehashed after conversion and matched the baseline
exactly, including its Git state. No source-checkout files were changed.
After smoke tests, 40,502 retained working files also matched their original
hashes or symlink targets, excluding explicitly changed root migration files,
Git metadata, environments, and generated caches. No compared regular file
shared an inode with the original, and no copied symlink resolved into it.
The temporary baseline and verification tools are retained as ignored evidence
under `scratch/gwz-migration/`, not as supported workspace dependencies.

Focused migration smoke tests: **58 passed** across lifecycle construction,
render-attempt ownership, the generic mount engine, and Qt/Tk lazy catalogs.
This is not a claim that the complete multi-project test suites were run.

## Acceptance Before Publication

1. Review the root migration diff separately from existing member changes.
2. Confirm the current fifteen-member inventory and intended local branch revisions.
3. Decide the workspace root's hosted repository. Its current remote is still
   the original `grip-dev` repository; do not blindly push it as a new workspace.
4. Commit only accepted migration changes and the initial GWZ configuration.
   Do not sweep existing member work into that commit unintentionally.
5. After acceptance, restart agents in this workspace and use GWZ local clones
   for independent work lanes.

The staged transition was subsequently committed locally at `04ea776`. No tag,
remote creation, or push has been performed. The original checkout and
environment backups remain available.
