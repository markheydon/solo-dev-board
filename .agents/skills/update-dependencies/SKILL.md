---
name: update-dependencies
description: >-
  Updates declared project dependencies safely across package ecosystems. Use
  when checking or changing dependency versions, especially when a pinned
  language, SDK, runtime, or framework constrains the compatible release train.
---

# Update dependencies

Update the dependencies the user asked about, using the repository's existing
package-management conventions. Do not treat every dependency as independently
eligible for the newest version: first identify pinned frameworks and any
dependency families that follow their release train.

## Workflow

1. **Establish scope and repository rules.**
   - Read the applicable agent instructions, dependency documentation, and
     versioning policy before changing files.
   - Identify the requested dependency categories and whether the user wants
     an inventory, recommendations, or updates applied.
   - Preserve unrelated worktree changes. Do not expand a package update into
     a language/runtime migration, dependency replacement, or feature change.
2. **Inventory declared dependencies and version sources.**
   - Find the repository's manifests, central version files, lockfiles,
     tool-version pins, container/image pins, and CI action pins that are
     within the request.
   - Distinguish direct dependencies from transitive dependencies. Do not
     edit generated lockfiles by hand; use the ecosystem's package manager to
     regenerate them.
   - Follow central package management, version ranges, pinning, and grouping
     conventions already in use.
3. **Determine the pinned framework baseline.**
   - For .NET, inspect `global.json` for the SDK version and roll-forward
     policy, and inspect project files and shared build files for every target
     framework (TFM). Check CI and container configuration for additional
     SDK/runtime constraints.
   - For other ecosystems, identify equivalent language, compiler, runtime,
     platform, and framework pins from their supported configuration files.
   - Keep SDK/runtime pins distinct from target frameworks and package
     versions. If the project has multiple or conflicting baselines, do not
     guess which one governs; report the conflict and ask for direction when
     it changes the update choice.
4. **Classify dependencies before selecting versions.**
   - Mark a dependency as **framework-aligned** only when authoritative
     compatibility documentation, release notes, or a published support
     matrix demonstrates that its release train follows the pinned framework.
     Similar names or matching version numbers alone are not evidence.
   - For framework-aligned dependencies, select the latest stable version in
     the major/release train aligned with the pinned framework. Establish the
     mapping from authoritative sources; do not assume that the package major
     equals the framework major. Check all packages in a coordinated family
     for consistent supported versions.
   - For independent dependencies, select the latest stable version currently
     published. Verify that it supports every relevant target and the project's
     other pinned dependencies before applying it.
   - Treat previews, release candidates, and other prereleases as opt-in. Do
     not switch to a prerelease unless the user or repository policy requests
     it.
5. **Confirm compatibility and upgrade impact.**
   - Check authoritative package metadata and upstream release notes for
     supported frameworks, runtime requirements, deprecations, breaking
     changes, and required migration steps.
   - Consider constraints from the full dependency graph, including peer
     dependencies, coordinated package families, plugins, and lockfiles.
   - If the latest stable independent version is incompatible, do not silently
     substitute an older version or change the framework pin. Explain the
     constraint and recommend a compatible choice or ask the user.
   - If reliable version or compatibility information is unavailable, state
     that limitation rather than claiming the selected version is current or
     compatible.
6. **Apply the smallest coherent update.**
   - Use existing package-manager commands and repository scripts. Update only
     in-scope dependency declarations and the lockfiles they require.
   - Keep coupled packages on a supported, consistent release train. Preserve
     existing version-range and pinning policies.
   - Do not change language, SDK, runtime, target-framework, or platform pins
     merely to make a package update work. Treat such a migration as separate
     work requiring explicit user direction.
   - Do not add or remove dependencies, change CI policy, or apply unrelated
     automated fixes unless requested.
7. **Validate and report.**
   - Run the repository's documented restore, format, build, and relevant test
     commands. Add focused validation for affected applications or packages
     where the repository provides it.
   - Review the final diff for unrelated files, stale lockfiles, inconsistent
     family versions, and generated-file changes. Resolve failures caused by
     the update; report unrelated pre-existing failures separately.
   - Summarise each meaningful version change, its selection rule (aligned
     train or latest stable), compatibility evidence, files changed, validation
     commands and results, and any unresolved limitations.

## .NET guidance

For .NET repositories, use the actual pinned SDK and all target frameworks as
the compatibility baseline. `global.json` pins SDK selection; `TargetFramework`
or `TargetFrameworks` in project/shared build configuration declares what the
projects target. Neither value alone proves that a package family is aligned
to that .NET release.

Check upstream support and release-train information for each suspected
framework family. Examples that may require this check include
`Microsoft.Extensions.*`, Entity Framework Core, ASP.NET Core, and Aspire. Do
not assume every package with a `Microsoft.*` or `Aspire.*` identifier has the
same alignment rule. Resolve family-specific release mappings and compatibility
from their official documentation or release notes.

Preserve the pinned SDK major and target framework by default. If the user
explicitly asks to update the .NET SDK or target framework, treat that as a
separate coordinated migration: update the relevant pins and dependent
framework families together, then run the repository's prescribed validation.

## Completion checklist

- [ ] Update scope and repository versioning rules were followed.
- [ ] SDK/runtime pins and all applicable target frameworks were identified.
- [ ] Framework alignment was supported by authoritative evidence, not inferred
      from package names or coincidentally matching version numbers.
- [ ] Aligned dependencies use the latest stable version in the matching
      supported train; independent dependencies use the latest stable version
      that is compatible with the project.
- [ ] SDK/runtime pins were preserved unless explicitly in scope.
- [ ] Package-manager lockfiles and repository validation are up to date.
- [ ] The final report names changes, evidence, validation results, and any
      unresolved constraints.
