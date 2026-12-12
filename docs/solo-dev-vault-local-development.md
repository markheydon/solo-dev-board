# Solo Dev Vault for local Aspire development

> **Audience:** Maintainers using the dev container (or any environment with `sv` and Azure CLI). Fork contributors without access to the shared dev vault should use [Path A in Getting Started](getting-started.md#path-a-local-secrets-no-azure) (`aspire secret set`, no Azure).

[Solo Dev Vault](https://github.com/markheydon/solo-dev-vault) loads GitHub credential **values** from Azure Key Vault into the **child process only** when you run `sv run`. The repository commits a non-secret map at the root in [`solo-vault.json`](../solo-vault.json).

This guide describes the maintainer workflow that pairs Solo Dev Vault with **Aspire AppHost parameters** and optional **Path B** vault settings in gitignored `appsettings.Development.json`.

## When to use this guide

- You work in the **Solo Hub Board dev container** (or otherwise have `sv` on PATH and RBAC on `kv-solodevboard-dev`).
- You want one place for GitHub PAT, client ID, and client secret without copying them into `aspire secret set` on every machine.
- You want to switch between **PAT-only local trusted mode** and **hosted sign-in** locally by toggling a single parameter.

## Prerequisites

| Requirement | Notes |
| --- | --- |
| `sv` | Installed via the dev container feature or [Solo Dev Vault install guide](https://github.com/markheydon/solo-dev-vault/blob/main/docs/how-to/install-sv.md). Confirm with `sv --version`. |
| Azure CLI | `az login` as an identity with **Key Vault Secrets User** on `kv-solodevboard-dev`. |
| Aspire CLI | Version aligned with AppHost packages (see [Getting Started](getting-started.md#prerequisites)). |
| `appsettings.Development.json` | Copy from [`appsettings.Development.json.example`](../src/SoloDevBoard.AppHost/appsettings.Development.json.example) and adjust allow-lists. |

## How the pieces fit together

| Concern | Source |
| --- | --- |
| Secret values (`gh-pat`, `gh-app-client-id`, `gh-app-client-secret`) | Key Vault `kv-solodevboard-dev`, injected by `sv run` as `Parameters__*` environment variables |
| Auth **mode** and admission allow-lists | Gitignored `appsettings.Development.json` (or `Parameters__*` env vars) |
| Path B vault binding (optional fallback) | `auth-secrets-vault-name` and `auth-secrets-vault-resource-group` in the same Development file |

Aspire maps hyphenated parameter names to environment variables with underscores, for example `gh-app-client-id` → `Parameters__gh_app_client_id`. The committed [`solo-vault.json`](../solo-vault.json) maps those names to Key Vault secret names.

**Important:** `solo-vault.json` does **not** set `hosted-sign-in-enabled`. If that parameter is `true`, the UI uses hosted sign-in even when a PAT exists in the vault. For PAT-only local trusted mode, keep `hosted-sign-in-enabled` as `false`.

When `sv run` injects active `Parameters__gh_*` values, they override Path B Key Vault bindings on the AppHost (same rule as [Azure Key Vault setup](azure-key-vault-setup.md)). That is intentional for this workflow: secrets flow through parameters, not only through the `auth-secrets` Aspire resource.

## Dev vault secrets

Populate `kv-solodevboard-dev` as described in [Azure Key Vault setup](azure-key-vault-setup.md#populate-vault-secrets-match-your-auth-mode). For the `sv` toggle workflow, also store:

| Key Vault secret name | Used when |
| --- | --- |
| `gh-pat` | PAT-only local trusted mode (real PAT); hosted sign-in (store `-`) |
| `gh-app-client-id` | Hosted sign-in (`sv` → `Parameters__gh_app_client_id`); optional in vault for PAT mode |
| `gh-app-client-secret` | Hosted sign-in (real secret); PAT mode (store `-`) |

Aspire deploy and pure Path B (without `sv`) still read only `gh-pat` and `gh-app-client-secret` from the vault resource. The client ID in Key Vault is for **`sv run`** maintainers, not for `GetSecret` in the AppHost graph.

## Local Development file (mode toggle)

Create `src/SoloDevBoard.AppHost/appsettings.Development.json` from the [example](../src/SoloDevBoard.AppHost/appsettings.Development.json.example). Typical maintainer content:

- `hosted-sign-in-enabled`: `false` for day-to-day PAT work; change to `true` to test hosted sign-in.
- `hosted-admission-enabled`, `allowed-user-logins`, and/or `allowed-org-logins`: keep configured so hosted tests do not need extra edits.
- Vault name and resource group for Path B.
- Do **not** put secret values or `gh-app-client-id` in this file when using `solo-vault.json` (client ID comes from the vault via `sv`).

## Run Aspire

Run from the **repository root** (`solo-vault.json` is not discovered from parent directories).

**PAT-only local trusted mode** (`hosted-sign-in-enabled` is `false`):

```bash
az login
sv run aspire start --apphost src/SoloDevBoard.AppHost/SoloDevBoard.AppHost.csproj
aspire wait web --non-interactive
aspire describe
```

**Hosted sign-in** (set `hosted-sign-in-enabled` to `true`, restart AppHost):

```bash
az login
sv run aspire start --apphost src/SoloDevBoard.AppHost/SoloDevBoard.AppHost.csproj
aspire wait web --non-interactive
```

Use `aspire run` instead of `aspire start` when you want a foreground session. Plain `aspire start` without `sv run` leaves OAuth parameters empty unless you use Path A (`aspire secret set`) or pure Path B placeholders plus `Azure__SubscriptionId`.

## Verify startup

```bash
aspire logs web --non-interactive
```

| Mode | Expected log line |
| --- | --- |
| PAT-only local trusted mode | `GitHub auth: PAT-only local trusted mode is active.` |
| Hosted sign-in | `GitHub auth: hosted sign-in is active.` |

If `web` exits immediately, look for `Hosted sign-in is enabled but GitHub App OAuth credentials are incomplete` (missing client ID or secret). Confirm you started with `sv run` from the repo root and that `gh-app-client-id` exists in the dev vault.

For hosted sign-in, register `{https-endpoint}/auth/callback` on your GitHub App after the first start (`aspire describe`).

## Run unit tests

The unit test filter does not require GitHub credentials. `sv run` is optional but valid:

```bash
dotnet build SoloDevBoard.UnitTests.slnf -c Release -warnaserror
sv run dotnet test SoloDevBoard.UnitTests.slnf -c Release --no-build
```

E2E tests need a running `web` instance and separate Playwright setup; see [Getting Started](getting-started.md#running-locally) and [`tests/SoloDevBoard.E2E.Tests/README.md`](../tests/SoloDevBoard.E2E.Tests/README.md).

## Troubleshooting

| Symptom | Likely cause | Action |
| --- | --- | --- |
| GitHub sign-in UI in PAT mode | `hosted-sign-in-enabled` is `true` | Set it to `false` in `appsettings.Development.json` and restart |
| `web` fails hosted validation | Started without `sv run` | Use `sv run aspire …` from repo root |
| `There is no manifest in the current directory` | Wrong working directory | `cd` to repository root |
| Key Vault `ForbiddenByRbac` | Missing Secrets User | Assign RBAC on `kv-solodevboard-dev` (see Key Vault setup doc) |
| Hosted works but PAT calls fail | Vault still has `gh-pat` as `-` | Set a real PAT secret for PAT-mode testing |

## Related documentation

- [Getting Started](getting-started.md) — authentication modes and Path A / Path B
- [Azure Key Vault setup](azure-key-vault-setup.md) — vault creation and RBAC
- [Key Vault secret inventory](../plan/KEY_VAULT_SECRET_INVENTORY.md) — deploy-tier secret names
- [AppHost README](../src/SoloDevBoard.AppHost/README.md) — parameter cheat sheet