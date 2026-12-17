# Python project decisions

Choose the smallest layout that supports how users run or install the code.

- **Standalone script** — Keep a single file when the standard library suffices.
  Use inline script metadata for third-party dependencies if the script should
  remain self-contained. Run `uv run --script script.py` for inline metadata
  or `python script.py` for a standard-library script. Exercise representative
  inputs and a realistic failure case.
- **Application** — For a maintained CLI, service, or job, track `pyproject.toml`
  and `uv.lock` together. Declare `requires-python` and runtime dependencies in
  `[project]`. Add packaging only when installation or an entry point needs it.
- **Library** — Configure a build backend in `pyproject.toml` and declare the
  supported Python and dependency ranges for consumers. Keep any development
  lock separate from those compatibility promises. Verify the public API from
  an installed wheel outside the source tree.

For applications and libraries, put Ruff and pytest in the `dev` group under
`[dependency-groups]`. Run `ruff check`, `ruff format --check`, and `pytest`
locally and in selected CI. When running checks from a local uv project with
a tracked lockfile, prefix each command with `uv run --locked` to catch stale locks.
Cover the first useful behavior and its important failure modes. Annotate
public interfaces and add a type checker only for a concrete risk or contract.

For a uv-managed application, follow the selected [Docker workflow](docker.md).
Include `pyproject.toml` and `uv.lock` in each build and exclude the host `.venv`
from the build context.

- For development or testing, run `uv sync --locked` with the dev group during
  the image build so commands can run offline without installing packages at
  startup. If mounting the source at runtime, keep the container's virtual
  environment outside the bind mount. Put the prebuilt environment's `bin`
  directory first on `PATH` and run checks directly without `uv run`.
- Only for a selected runtime image, include the application source in the
  build, run `uv sync --locked --no-dev`, and smoke-test the runtime entry point
  without development dependencies.
