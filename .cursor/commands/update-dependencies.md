# Update dependencies

Update central NuGet package versions in [`Directory.Packages.props`](../../Directory.Packages.props) for the repository target framework. Do not use `dotnet package list --outdated` or `dotnet package update` alone: they report or apply the absolute latest on the feed, including the next .NET runtime train and other versions that are not the right choice for this repo.

Use the deterministic helper [`scripts/update-central-packages.sh`](../../scripts/update-central-packages.sh) instead.

## Classification (summary)

The script reads the single `TargetFramework` from all `*.csproj` files (today `net10.0`). It only changes `Version` values on existing `<PackageVersion>` entries.

| Kind | Behaviour |
| --- | --- |
| **Runtime train** | `Microsoft.AspNetCore.*`, `Microsoft.EntityFrameworkCore.*`, `Microsoft.Extensions.*` (only when every stable `M.x` release on the train is `M.0.*`), `Npgsql*`, and `Microsoft.OpenApi` on `net10.0` (stay on 2.x): latest stable `M.0.*` for the framework major, never the next train. |
| **Out-of-band extensions** | Same families when the package publishes `M.minor` with minor greater than 0 (e.g. `Microsoft.Extensions.Http.Resilience`): newest stable whose `lib/` or `ref/` assets support the target TFM. |
| **Other packages** | Newest stable with TFM-compatible assets, or newest stable when the package is build-only (no `lib`/`ref`, e.g. MinVer). |
| **Aspire** | Apply patch/minor on the current major only; report `aspire-major-held` and leave the pin when the newest compatible release is a higher major (deliberate migration). |

Never downgrade a pin. Prereleases are ignored unless the pin itself is a prerelease.

Full rules are encoded in [`scripts/update-central-packages.py`](../../scripts/update-central-packages.py). Do not change [`.github/dependabot.yml`](../../.github/dependabot.yml) as part of this command unless the user asks.

## Instructions

1. Run a dry run from the repository root and show the full table:

   ```bash
   ./scripts/update-central-packages.sh
   ```

   Columns: package, requested, selected, reason (`runtime-train`, `latest-compatible`, `aspire-major-held`, `unchanged`).

2. If there are changes to apply, re-run with `--apply`:

   ```bash
   ./scripts/update-central-packages.sh --apply
   ```

   Only `Version="..."` attributes on `<PackageVersion>` lines may change. Keep comments, grouping, and attribute order.

3. If the **MudBlazor** version changes, refresh [`.agents/skills/mudblazor/`](../../.agents/skills/mudblazor/) in the same change per [`CONVENTIONS.md`](../../CONVENTIONS.md).

4. Validate:

   ```bash
   dotnet format SoloDevBoard.slnx --verify-no-changes
   dotnet build SoloDevBoard.slnx -c Release -warnaserror
   ./scripts/test-unit.sh -c Release --no-build
   ```

5. Do not commit or open a pull request unless the same request asks for that.

## Output

- Summarise what would change or what was applied, grouped by reason.
- Call out any `aspire-major-held` rows and any MudBlazor skill refresh still needed.
- If the dry run reports no changes, say so briefly.