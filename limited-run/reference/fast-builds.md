# Fast GitHub builds

Read before writing or editing a file in `.github/workflows/`, or when a run is slow. Every point applies to every
workflow written or edited; one left out only when the project shows it breaks the build, named in reply.

1. Triggers: `push` limited by `branches` to the ones that ship and by `paths-ignore` (`**.md`, `docs/**`, files
   the build never reads); `workflow_dispatch` kept.
2. Top level: `concurrency` with `group: ${{ github.workflow }}-${{ github.ref }}` and `cancel-in-progress: true`.
3. One job on `ubuntu-latest`, other OS only for a target that needs it; `timeout-minutes` on every job, about
   twice a normal run.
4. `actions/checkout` at default depth; `fetch-depth: 0` only when the build reads history or tags.
5. Dependencies cached: setup action's own cache input (`cache` of `actions/setup-node`, `actions/setup-python`,
   `actions/setup-java`), else `actions/cache` keyed on the lock file hash. Install from lock file (`npm ci`,
   `pnpm install --frozen-lockfile`). Build tool with its own cache (Gradle, Cargo, ccache, `.next/cache`): cached
   the same way.
6. New build workflow holds only steps making the output: no lint, test, docs, image or matrix nobody asked for.
   Existing workflow: steps kept, made faster; removing a step = question to the user.
7. Matrix only for targets the user ships, `fail-fast: true`.
8. Artifact: build output only, `retention-days: 1`, `compression-level: 0` when output is already compressed
   (zip, images, binaries).
9. Version of each action read from its README, never memory.
10. After first green run: `gh run view <id> --json jobs --jq '.jobs[].steps[] | [.name, .startedAt,
    .completedAt]'`, slowest step cut or cached, one more run. Reply gives run time before and after.
