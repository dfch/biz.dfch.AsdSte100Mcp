# The one entry point for the gates, locally: each gate is one recipe
# (GraphMgr convention). CI integration is not wired up -- the workflows run
# the same commands directly.
#
# Install just once: uv tool install rust-just

# List the recipes.
default:
    @just --list

# Gate: ruff format --check + ruff check.
lint:
    uv run --frozen ruff format --check && uv run --frozen ruff check

# Gate: the unittest suite.
test:
    uv run --frozen python -m unittest discover -v -s tests -t . -p "test_*.py"

# Regenerate the packaged harness bundle from the .opencode/ tree; commit the result.
harness-bundle:
    uv run --frozen asdste100-mcp harness-bundle
