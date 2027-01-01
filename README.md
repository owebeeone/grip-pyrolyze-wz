# grip-pyrolyze-wz

GWZ development workspace for GRIP, Pyrolyze, Astichi, YIDL, and YIDL lifecycle.
The canonical workspace is hosted at `owebeeone/grip-pyrolyze-wz`. GWZ tracks
the coordinated member revisions in `gwz.conf/gwz.lock.yml`. Each member is a
self-contained Git repository with its own history and remote.

For the original transition from the submodule layout, see
[the migration verification record](dev-docs/GWZMigration.md).

## Build an application

[Start a new desktop app with Gryth](https://github.com/owebeeone/pyrolyze-gryth/blob/main/docs/start-a-new-desktop-app.md)
using Python and PyPI. You can give the guide directly to a coding assistant.

## Python 0.1.0 release

The release includes [PyRolyze](https://pypi.org/project/pyrolyze/0.1.0/),
the [Qt](https://pypi.org/project/pyrolyze-qt6/0.1.0/) and
[Tkinter](https://pypi.org/project/pyrolyze-tk/0.1.0/) backends,
[GRIP for Python](https://pypi.org/project/grip-core-py/0.1.0/), and
the [GRIP integration](https://pypi.org/project/grip-pyrolyze/0.1.0/).
See the [PyRolyze release notes](https://github.com/owebeeone/pyrolyze/releases/tag/v0.1.0),
the [GRIP quickstart](https://github.com/owebeeone/pyrolyze/blob/main/docs/user/GRIP_Quickstart.md)
and the [GRIP demo](https://github.com/owebeeone/grip-py-demo).
AppKit and Dear PyGui are works in progress.

## Workspace Commands

With the GWZ CLI installed, run these commands from the workspace root:

```sh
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
