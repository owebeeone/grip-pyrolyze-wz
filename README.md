# grip-pyrolyze-wz

GWZ development workspace for GRIP, Pyrolyze, Astichi, YIDL, and YIDL lifecycle.
Member directories are ordinary, self-contained Git repositories, not submodules.

## Migration Status

This workspace was copied from the existing development checkout using APFS
copy-on-write and converted locally. The original remains the fallback.
Repository history, branches, tags, staged changes, and unfinished work were
preserved. The migration is committed locally; it has not been pushed.

Read [the migration verification record](dev-docs/GWZMigration.md) before accepting
the migration or publishing it. The root still has the original `grip-dev`
remote; a publication destination must be decided before pushing. Initial GWZ
configuration is committed and available for GWZ local-clone lanes.

## Workspace Commands

Activate the workspace environment to select the current Rust GWZ CLI ahead
of the stale Python launcher, or invoke `.venv/bin/gwz` directly:

```sh
source .venv/bin/activate
gwz ls --local
gwz status
gwz diff
gwz forall -- git status --short
```

Do not run submodule initialization or update commands in this workspace.
Read `AGENTS.md` and `AGENTS_GWZ.md` before agent work.

## Python Environment

The root environment was rebuilt with the existing third-party package versions
and editable installations pointing at this workspace:

```sh
source .venv/bin/activate
cd pyrolyze
python -m pytest tests/test_runtime_context_state_lcm_construction.py -q
```

The copied root and four project environments are retained as
`.venv-before-gwz` beside their replacements. Those backups contain old paths;
do not activate them. The obsolete project viewer and submodule-info server
were removed. Remaining submodule-oriented setup tools have not been adapted
or verified for GWZ.

## Existing Design Documents

The root `docs/` directory and member development documentation were preserved.
`docs/GRIPPY_SPEC.md` contains the package/API transition specification.
