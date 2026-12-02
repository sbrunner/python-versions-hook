# Python versions hook

Python versions hook is a [pre-commit](https://pre-commit.com/) hook to maintain the Python versions in sync.

Support:

- [Poetry](https://python-poetry.org/) as version provider and update classifiers in `pyproject.toml`.
- [Mypy](https://mypy.readthedocs.io/en/stable/) in `pyporoject.toml` and in `.prospector.yaml`.
- [Pyupgrade](https://pypi.org/project/pyupgrade/) as pre-commit hook.
- [Ruff](https://docs.astral.sh/ruff/) in `pyporoject.toml` and in `.prospector.yaml`.
- [Prospector](https://prospector.landscape.io/) in `.prospector.yaml` for Mypy and Ruff.
- [PEP-621](https://peps.python.org/pep-0621/) in `pyproject.toml`.
- [Pyenv](https://github.com/pyenv/pyenv) in `.python-version`.
- [nvm](https://github.com/nvm-sh/nvm) in `.nvmrc` for the Node.js version.
- [pre-commit](https://pre-commit.com/) in `.pre-commit-config.yaml`.
- [jsonschema-gentypes](https://developer.mend.io/github/sbrunner/jsonschema-gentypes) in `jsonschema-gentypes.yaml`.

## Adding to your `.pre-commit-config.yaml`

```yaml
repos:
  - repo: https://github.com/sbrunner/python-versions-hook
    rev: <version> # Use the ref you want to point at
    hooks:
      - id: python-versions
```

## How it works

This hook automatically keeps your Python version settings consistent across various configuration files in your project. When you run the hook, it:

1. Detects the Python versions your project supports from your Poetry dependencies or PEP-621 `requires-python` field
2. Updates the following based on the supported versions:
   - Python classifiers in `pyproject.toml`.
   - Mypy's `python_version` setting in both `pyproject.toml` and `.prospector.yaml`.
   - Ruff's `target-version` setting in both `pyproject.toml` and `.prospector.yaml`.
   - Black's `target-version` setting in `pyproject.toml`.
   - Pyupgrade's `--py{version}-plus` argument in `.pre-commit-config.yaml`.
   - Python version in `jsonschema-gentypes.yaml`.
   - Python version in `.python-version` if the file exists.
   - Default Python version in `.pre-commit-config.yaml` if already defined.

The hook also keeps the Node.js version in sync: when a `.nvmrc` file is present and `.pre-commit-config.yaml`
already defines `default_language_version.node`, the configured version is compared to the `.nvmrc` spec.
If it does not match (or is not a full `major.minor.patch` version), it is replaced by the most recent full
version for that spec, resolved via [nodejs.org](https://nodejs.org/dist/index.json). This is required because
pre-commit builds the Node.js environment with `nodeenv`, which needs a full version (a bare major such as
`22` is not usable). If `default_language_version.node` is not already defined, it is left untouched.

## Usage

Once installed as a pre-commit hook, it will run automatically when you commit changes to your repository.

You can also run it manually with:

```bash
pre-commit run python-versions --all-files
```

## Options

The options are stored in the `pyproject.toml` file under the `[tool.python-versions-hook]` section.

- `keep-requires-python`: Controls whether the hook modifies the `requires-python` field in the `pyproject.toml` file.
  - When `false` (default): The hook will automatically update the `requires-python` field.
  - When `true`: The hook will not modify the `requires-python` field (preserves its existing value).
- `keep-project-dependencies`: Controls the pruning of the `project.dependencies` and `project.optional-dependencies`
  sections generated from the Poetry section, see [Tweak dependency](#tweak-dependency).
  - When `false` or absent (default): The orphan entries are pruned:
    - The dependencies marked as `optional = true` are removed from `project.dependencies`
      (they are published in the extras).
    - The dependencies that are no longer in an extra of `tool.poetry.extras` are removed
      from the corresponding `project.optional-dependencies` list.
    - The extras that no longer exist in `tool.poetry.extras` are removed from
      `project.optional-dependencies` if they become empty.
    - The dependencies unknown in the Poetry section are never pruned.
  - When `true`: No pruning is done, the existing entries are kept (only additions and updates).
  - When it is a list of package names: The pruning is done except for the listed packages that are
    kept in the project sections.

## Tweak dependency

This project can also be used as a replacement of the [Poetry plugin tweak dependencies version](https://github.com/sbrunner/poetry-plugin-tweak-dependencies-version) project.

The configuration is like that:

```toml
[tool.tweak-poetry-dependencies-versions]
default = "(present|major|minor|patch|full)" # Default to `full`
"<package>" = "(present|major|minor|patch|full|<alternate version>)"
```

And he will fill the PEP 631 `project.dependencies` and `project.optional-dependencies` section from the
Poetry section with values that respect the configuration:

- `present` => Just add the package as dependency.
- `major` => Just fix the major version; the `0.x` versions are unstable, the constraint is `<2` for them.
- `minor` => Just fix the major and minor version.
- `patch` => Just fix the major, minor and patch version.
- `full` => Get the full version from the Poetry section.
- `<alternate version>` => use is as a version.

The orphan entries in `project.dependencies` and `project.optional-dependencies` are pruned,
this can be controlled with the `keep-project-dependencies` option, see [Options](#options).
