# Copyright (c) 2023-2026, Stéphane Brunner

import tempfile
from pathlib import Path

import multi_repo_automation as mra

from python_versions_hook import _tweak_dependency_version


def test_tweak_dependency_version_add() -> None:
    with mra.EditTOML(Path(__file__).parent / "test_data" / "test_pyproject_no_project.toml") as edit:
        _tweak_dependency_version(edit)

        assert edit["project"]["optional-dependencies"]["extra"] == ["pkg_in_extra==1.2.3"]
        assert set(edit["project"]["dependencies"]) == {
            "pkg_major<2,>=1",
            "pkg_minor<1.3,>=1.2",
            "pkg_patch<1.2.4,>=1.2.3",
            "pkg_patch_error==1.2",
            "pkg_present",
            "pkg_no==1.2.3",
            "pkg_extra[extra]==1.2.3",
            "pkg_set<3.0.0,>=1.0.0",
        }


def test_tweak_dependency_version_replace() -> None:
    with mra.EditTOML(Path(__file__).parent / "test_data" / "test_pyproject.toml") as edit:
        _tweak_dependency_version(edit)

        assert edit["project"]["optional-dependencies"]["extra"] == ["pkg_in_extra==1.2.3"]
        assert set(edit["project"]["dependencies"]) == {
            "pkg_only==2.3.4",
            "pkg_major<2,>=1",
            "pkg_minor<1.3,>=1.2",
            "pkg_patch<1.2.4,>=1.2.3",
            "pkg_patch_error==1.2",
            "pkg_present",
            "pkg_no==1.2.3",
            "pkg_extra[extra]==1.2.3",
            "pkg_set<3.0.0,>=1.0.0",
        }


def test_tweak_dependency_version_poetry_add() -> None:
    """Test that function does nothing when no configuration is present."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = ["requests==2.25.1", "beaker (>=1.13.0,<2.0.0)"]

[tool.poetry.dependencies]
requests = "2.25.1"

[tool.poetry-plugin-tweak-dependencies-version]
default = "present"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            assert "beaker" in edit["tool"]["poetry"]["dependencies"]


def test_tweak_dependency_version_no_config() -> None:
    """Test that function does nothing when no configuration is present."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = ["requests==2.25.1"]

[tool.poetry.dependencies]
requests = "2.25.1"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            original_deps = edit.get("project", {}).get("dependencies", [])[:]
            _tweak_dependency_version(edit)
            # Should remain unchanged
            assert edit.get("project", {}).get("dependencies", []) == original_deps


def test_tweak_dependency_version_legacy_config_name() -> None:
    """Test that function works with legacy configuration name."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = ["requests==2.25.1"]

[tool.poetry.dependencies]
requests = "2.25.1"

[tool.poetry-plugin-tweak-dependencies-version]
requests = "major"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            assert "requests<3,>=2" in edit["project"]["dependencies"]


def test_tweak_dependency_version_major_modifier() -> None:
    """Test major version modifier."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = []

[tool.poetry.dependencies]
test_pkg = "2.5.3"

[tool.tweak-poetry-dependencies-versions]
test_pkg = "major"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            assert "test_pkg<3,>=2" in edit["project"]["dependencies"]


def test_tweak_dependency_version_major_modifier_zero_version() -> None:
    """Test major version modifier on a 0.x version, `>=0` excludes nothing and is omitted."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = []

[tool.poetry.dependencies]
test_pkg = "0.4.5"

[tool.tweak-poetry-dependencies-versions]
test_pkg = "major"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            assert "test_pkg<2" in edit["project"]["dependencies"]


def test_tweak_dependency_version_minor_modifier() -> None:
    """Test minor version modifier."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = []

[tool.poetry.dependencies]
test_pkg = "2.5.3"

[tool.tweak-poetry-dependencies-versions]
test_pkg = "minor"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            assert "test_pkg<2.6,>=2.5" in edit["project"]["dependencies"]


def test_tweak_dependency_version_patch_modifier() -> None:
    """Test patch version modifier."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = []

[tool.poetry.dependencies]
test_pkg = "2.5.3"

[tool.tweak-poetry-dependencies-versions]
test_pkg = "patch"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            assert "test_pkg<2.5.4,>=2.5.3" in edit["project"]["dependencies"]


def test_tweak_dependency_version_full_modifier() -> None:
    """Test full version modifier (exact version)."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = []

[tool.poetry.dependencies]
test_pkg = "2.5.3"

[tool.tweak-poetry-dependencies-versions]
test_pkg = "full"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            assert "test_pkg==2.5.3" in edit["project"]["dependencies"]


def test_tweak_dependency_version_present_modifier() -> None:
    """Test present modifier (no version constraint)."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = []

[tool.poetry.dependencies]
test_pkg = "2.5.3"

[tool.tweak-poetry-dependencies-versions]
test_pkg = "present"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            assert "test_pkg" in edit["project"]["dependencies"]
            # Should not have version constraints
            deps_without_constraints = [dep for dep in edit["project"]["dependencies"] if dep == "test_pkg"]
            assert len(deps_without_constraints) == 1


def test_tweak_dependency_version_custom_constraint() -> None:
    """Test custom version constraint."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = []

[tool.poetry.dependencies]
test_pkg = "2.5.3"

[tool.tweak-poetry-dependencies-versions]
test_pkg = ">=2.0.0,<3.0.0"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            assert "test_pkg<3.0.0,>=2.0.0" in edit["project"]["dependencies"]


def test_tweak_dependency_version_with_extras() -> None:
    """Test dependency with extras."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = []

[tool.poetry.dependencies]
test_pkg = { version = "2.5.3", extras = ["dev", "test"] }

[tool.tweak-poetry-dependencies-versions]
test_pkg = "major"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            # Should preserve extras
            deps_with_extras = [dep for dep in edit["project"]["dependencies"] if "[dev,test]" in dep]
            assert len(deps_with_extras) == 1
            assert "test_pkg[dev,test]<3,>=2" in edit["project"]["dependencies"]


def test_tweak_dependency_version_optional_dependency() -> None:
    """Test optional dependency handling."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = []

[project.optional-dependencies]
dev = []

[tool.poetry.dependencies]
test_pkg = { version = "2.5.3", optional = true }

[tool.poetry.extras]
dev = ["test_pkg"]

[tool.tweak-poetry-dependencies-versions]
test_pkg = "major"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            # Should appear in optional dependencies, not main dependencies
            assert "test_pkg<3,>=2" in edit["project"]["optional-dependencies"]["dev"]
            assert "test_pkg<3,>=2" not in edit["project"]["dependencies"]


def test_tweak_dependency_version_default_modifier() -> None:
    """Test default modifier when none specified."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = []

[tool.poetry.dependencies]
test_pkg = "2.5.3"

[tool.tweak-poetry-dependencies-versions]
default = "major"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            # Should use default modifier
            assert "test_pkg<3,>=2" in edit["project"]["dependencies"]


def test_tweak_dependency_version_invalid_version() -> None:
    """Test handling of invalid version strings."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = []

[tool.poetry.dependencies]
test_pkg = "invalid.version.string"

[tool.tweak-poetry-dependencies-versions]
test_pkg = "major"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            # Should skip invalid versions
            assert edit["project"]["dependencies"] == []


def test_tweak_dependency_version_python_dependency_skipped() -> None:
    """Test that python dependency is skipped."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = []

[tool.poetry.dependencies]
python = "^3.8"
test_pkg = "2.5.3"

[tool.tweak-poetry-dependencies-versions]
python = "major"
test_pkg = "major"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            # Python should be skipped, test_pkg should be processed
            assert "python" not in str(edit["project"]["dependencies"])
            assert "test_pkg<3,>=2" in edit["project"]["dependencies"]


def test_tweak_dependency_version_prune_optional_dependency() -> None:
    """Test that an optional dependency is pruned from the project dependencies."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = ["core_pkg<2,>=1", "opt_pkg<3,>=2"]

[tool.poetry.dependencies]
core_pkg = "1.2.3"
opt_pkg = { version = "2.5.3", optional = true }

[tool.poetry.extras]
dev = ["opt_pkg"]

[tool.tweak-poetry-dependencies-versions]
default = "major"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            assert list(edit["project"]["dependencies"]) == ["core_pkg<2,>=1"]
            assert list(edit["project"]["optional-dependencies"]["dev"]) == ["opt_pkg<3,>=2"]


def test_tweak_dependency_version_prune_extra_orphan() -> None:
    """Test that a dependency removed from an extra is pruned from the extra list."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = []

[project.optional-dependencies]
dev = ["old_pkg<2,>=1", "opt_pkg<3,>=2"]

[tool.poetry.dependencies]
old_pkg = { version = "1.2.3", optional = true }
opt_pkg = { version = "2.5.3", optional = true }

[tool.poetry.extras]
dev = ["opt_pkg"]

[tool.tweak-poetry-dependencies-versions]
default = "major"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            assert list(edit["project"]["optional-dependencies"]["dev"]) == ["opt_pkg<3,>=2"]


def test_tweak_dependency_version_prune_removed_extra() -> None:
    """Test that an extra removed from tool.poetry.extras is pruned if it becomes empty."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = []

[project.optional-dependencies]
removed = ["opt_pkg<3,>=2"]
dev = ["opt_pkg<3,>=2"]

[tool.poetry.dependencies]
opt_pkg = { version = "2.5.3", optional = true }

[tool.poetry.extras]
dev = ["opt_pkg"]

[tool.tweak-poetry-dependencies-versions]
default = "major"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            assert "removed" not in edit["project"]["optional-dependencies"]
            assert list(edit["project"]["optional-dependencies"]["dev"]) == ["opt_pkg<3,>=2"]


def test_tweak_dependency_version_prune_removed_extra_with_unknown_dependency() -> None:
    """Test that a removed extra is kept if it still contains unknown dependencies."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = []

[project.optional-dependencies]
removed = ["unknown_pkg<2,>=1", "opt_pkg<3,>=2"]

[tool.poetry.dependencies]
opt_pkg = { version = "2.5.3", optional = true }

[tool.tweak-poetry-dependencies-versions]
default = "major"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            assert list(edit["project"]["optional-dependencies"]["removed"]) == ["unknown_pkg<2,>=1"]


def test_tweak_dependency_version_keep_project_dependencies_true() -> None:
    """Test that no pruning is done with keep-project-dependencies set to true."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = ["core_pkg<2,>=1", "opt_pkg<3,>=2"]

[tool.python-versions-hook]
keep-project-dependencies = true

[tool.poetry.dependencies]
core_pkg = "1.2.3"
opt_pkg = { version = "2.5.3", optional = true }

[tool.poetry.extras]
dev = ["opt_pkg"]

[tool.tweak-poetry-dependencies-versions]
default = "major"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            assert set(edit["project"]["dependencies"]) == {"core_pkg<2,>=1", "opt_pkg<3,>=2"}
            assert list(edit["project"]["optional-dependencies"]["dev"]) == ["opt_pkg<3,>=2"]


def test_tweak_dependency_version_keep_project_dependencies_list() -> None:
    """Test that only the listed dependencies are kept with keep-project-dependencies as a list."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = ["core_pkg<2,>=1", "kept_pkg<3,>=2", "pruned_pkg<2,>=1"]

[tool.python-versions-hook]
keep-project-dependencies = ["Kept_Pkg"]

[tool.poetry.dependencies]
core_pkg = "1.2.3"
kept_pkg = { version = "2.5.3", optional = true }
pruned_pkg = { version = "1.2.3", optional = true }

[tool.poetry.extras]
dev = ["kept_pkg", "pruned_pkg"]

[tool.tweak-poetry-dependencies-versions]
default = "major"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            assert set(edit["project"]["dependencies"]) == {"core_pkg<2,>=1", "kept_pkg<3,>=2"}
            assert set(edit["project"]["optional-dependencies"]["dev"]) == {
                "kept_pkg<3,>=2",
                "pruned_pkg<2,>=1",
            }


def test_tweak_dependency_version_prune_canonical_name() -> None:
    """Test that the pruning matches the dependencies independently of the name spelling."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as f:
        f.write("""
[project]
dependencies = ["Foo_Bar<2,>=1"]

[tool.poetry.dependencies]
foo-bar = { version = "1.2.3", optional = true }

[tool.poetry.extras]
dev = ["foo-bar"]

[tool.tweak-poetry-dependencies-versions]
default = "major"
""")
        f.flush()

        with mra.EditTOML(Path(f.name)) as edit:
            _tweak_dependency_version(edit)
            assert list(edit["project"]["dependencies"]) == []
            assert list(edit["project"]["optional-dependencies"]["dev"]) == ["foo-bar<2,>=1"]
