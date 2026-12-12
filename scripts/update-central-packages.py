#!/usr/bin/env python3
"""Select central package versions for the repo target framework and optionally apply."""

from __future__ import annotations

import argparse
import io
import json
import re
import subprocess
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PACKAGES_PROPS = REPO_ROOT / "Directory.Packages.props"
NUGET_INDEX = "https://api.nuget.org/v3-flatcontainer"
PACKAGE_VERSION_RE = re.compile(
    r'<PackageVersion\s+Include="([^"]+)"\s+Version="([^"]+)"\s*/>'
)
TARGET_FRAMEWORK_RE = re.compile(r"<TargetFramework>\s*(net\d+\.\d+)\s*</TargetFramework>")

RUNTIME_FAMILIES = (
    "Microsoft.AspNetCore.",
    "Microsoft.EntityFrameworkCore.",
    "Microsoft.Extensions.",
    "Npgsql",
)


@dataclass(frozen=True)
class PackagePin:
    package_id: str
    version: str
    line: str


@dataclass(frozen=True)
class VersionDecision:
    package_id: str
    requested: str
    selected: str
    reason: str


def curl_bytes(url: str) -> bytes:
    result = subprocess.run(
        ["curl", "-fsSL", url],
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        stderr = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"curl failed for {url}: {stderr}")
    return result.stdout


def parse_version(version: str) -> tuple[int, int, int, str | None]:
    core, _, label = version.partition("-")
    parts = core.split(".")
    if len(parts) < 2:
        raise ValueError(f"Invalid version: {version}")
    while len(parts) < 3:
        parts.append("0")
    return int(parts[0]), int(parts[1]), int(parts[2]), label or None


def is_prerelease(version: str) -> bool:
    return "-" in version


def version_key(version: str) -> tuple[int, int, int, str]:
    major, minor, patch, label = parse_version(version)
    # Stable sorts after prerelease for same numeric parts.
    return major, minor, patch, label or ""


def discover_target_framework() -> str:
    tfms: set[str] = set()
    for csproj in REPO_ROOT.rglob("*.csproj"):
        if any(part in csproj.parts for part in ("bin", "obj")):
            continue
        text = csproj.read_text(encoding="utf-8")
        for match in TARGET_FRAMEWORK_RE.finditer(text):
            tfms.add(match.group(1))
    if not tfms:
        raise RuntimeError("No TargetFramework found in any .csproj file.")
    if len(tfms) > 1:
        raise RuntimeError(f"Multiple target frameworks found: {sorted(tfms)}")
    return next(iter(tfms))


def target_framework_major(tfm: str) -> int:
    match = re.fullmatch(r"net(\d+)\.\d+", tfm)
    if not match:
        raise ValueError(f"Unsupported target framework: {tfm}")
    return int(match.group(1))


def parse_net_tfm(tfm: str) -> tuple[int, int] | None:
    match = re.fullmatch(r"net(\d+)\.(\d+)", tfm)
    if not match:
        return None
    return int(match.group(1)), int(match.group(2))


def asset_supports_target(asset_tfm: str, target_tfm: str) -> bool:
    if asset_tfm in ("netstandard2.0", "netstandard2.1"):
        return True
    target = parse_net_tfm(target_tfm)
    if target is None:
        return False
    asset = parse_net_tfm(asset_tfm)
    if asset is None:
        return False
    t_major, t_minor = target
    a_major, a_minor = asset
    if a_major < t_major:
        return True
    if a_major == t_major and a_minor <= t_minor:
        return True
    return False


def read_package_pins() -> tuple[str, list[PackagePin]]:
    content = PACKAGES_PROPS.read_text(encoding="utf-8")
    pins: list[PackagePin] = []
    for line in content.splitlines():
        match = PACKAGE_VERSION_RE.search(line)
        if match:
            pins.append(
                PackagePin(
                    package_id=match.group(1),
                    version=match.group(2),
                    line=line,
                )
            )
    return content, pins


def fetch_all_versions(package_id: str) -> list[str]:
    url = f"{NUGET_INDEX}/{package_id.lower()}/index.json"
    data = json.loads(curl_bytes(url).decode("utf-8"))
    return data["versions"]


def fetch_lib_ref_tfms(package_id: str, version: str) -> set[str]:
    lower = package_id.lower()
    url = f"{NUGET_INDEX}/{lower}/{version}/{lower}.{version}.nupkg"
    payload = curl_bytes(url)
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        tfms: set[str] = set()
        for name in archive.namelist():
            if not (name.startswith("lib/") or name.startswith("ref/")):
                continue
            parts = name.split("/")
            if len(parts) < 2 or not parts[1]:
                continue
            tfms.add(parts[1])
        return tfms


_tfm_cache: dict[tuple[str, str], set[str]] = {}


def lib_ref_tfms(package_id: str, version: str) -> set[str]:
    key = (package_id.lower(), version)
    if key not in _tfm_cache:
        _tfm_cache[key] = fetch_lib_ref_tfms(package_id, version)
    return _tfm_cache[key]


def version_supports_target(package_id: str, version: str, target_tfm: str) -> bool:
    assets = lib_ref_tfms(package_id, version)
    if not assets:
        return False
    return any(asset_supports_target(asset, target_tfm) for asset in assets)


def filter_candidate_versions(
    package_id: str,
    versions: list[str],
    current_version: str,
) -> list[str]:
    if is_prerelease(current_version):
        return versions
    return [v for v in versions if not is_prerelease(v)]


def is_runtime_family(package_id: str) -> bool:
    if package_id == "Npgsql" or package_id.startswith("Npgsql."):
        return True
    return any(
        package_id.startswith(prefix)
        for prefix in RUNTIME_FAMILIES
        if prefix != "Npgsql"
    )


def is_build_only_package(package_id: str, version: str) -> bool:
    return len(lib_ref_tfms(package_id, version)) == 0


def would_downgrade(requested: str, selected: str) -> bool:
    return version_key(selected) < version_key(requested)


def on_runtime_train(package_id: str, tfm_major: int, versions: list[str]) -> bool:
    majors = [v for v in versions if parse_version(v)[0] == tfm_major]
    if not majors:
        return False
    return all(parse_version(v)[1] == 0 for v in majors)


def latest_runtime_train_version(
    package_id: str, tfm_major: int, versions: list[str]
) -> str | None:
    train = [
        v
        for v in versions
        if parse_version(v)[0] == tfm_major and parse_version(v)[1] == 0
    ]
    if not train:
        return None
    return max(train, key=version_key)


def latest_compatible_version(
    package_id: str,
    target_tfm: str,
    versions: list[str],
    *,
    max_major: int | None = None,
) -> str | None:
    for version in sorted(versions, key=version_key, reverse=True):
        major, _, _, _ = parse_version(version)
        if max_major is not None and major > max_major:
            continue
        if version_supports_target(package_id, version, target_tfm):
            return version
    return None


def select_version(
    pin: PackagePin,
    target_tfm: str,
    versions: list[str],
) -> VersionDecision:
    requested = pin.version
    candidates = filter_candidate_versions(pin.package_id, versions, requested)
    tfm_major = target_framework_major(target_tfm)
    package_id = pin.package_id

    if package_id == "Microsoft.OpenApi" and target_tfm == "net10.0":
        selected = latest_compatible_version(
            package_id, target_tfm, candidates, max_major=2
        )
        reason = "runtime-train" if selected else "unchanged"
        if selected is None:
            selected = requested
            reason = "unchanged"
        elif selected == requested:
            reason = "unchanged"
        else:
            reason = "runtime-train"
        return VersionDecision(package_id, requested, selected, reason)

    selected: str | None = None
    reason = "unchanged"

    if is_runtime_family(package_id) and on_runtime_train(
        package_id, tfm_major, candidates
    ):
        selected = latest_runtime_train_version(package_id, tfm_major, candidates)
        reason = "runtime-train"
    else:
        latest_stable = max(candidates, key=version_key) if candidates else None
        if latest_stable and is_build_only_package(package_id, latest_stable):
            selected = latest_stable
            reason = "latest-compatible"
        else:
            selected = latest_compatible_version(package_id, target_tfm, candidates)
            reason = "latest-compatible"

    if selected is None:
        selected = requested
        reason = "unchanged"
    elif would_downgrade(requested, selected):
        selected = requested
        reason = "unchanged"
    elif selected == requested:
        reason = "unchanged"
    elif package_id.startswith("Aspire."):
        if parse_version(selected)[0] > parse_version(requested)[0]:
            selected = requested
            reason = "aspire-major-held"
        else:
            reason = "latest-compatible"

    return VersionDecision(package_id, requested, selected, reason)


def apply_decisions(content: str, decisions: list[VersionDecision]) -> str:
    updates = {
        d.package_id: d.selected
        for d in decisions
        if d.selected != d.requested
    }
    if not updates:
        return content

    def replace_line(line: str) -> str:
        match = PACKAGE_VERSION_RE.search(line)
        if not match:
            return line
        package_id = match.group(1)
        if package_id not in updates:
            return line
        new_version = updates[package_id]
        return PACKAGE_VERSION_RE.sub(
            rf'<PackageVersion Include="{package_id}" Version="{new_version}" />',
            line,
            count=1,
        )

    return "\n".join(replace_line(line) for line in content.splitlines()) + "\n"


def print_table(decisions: list[VersionDecision]) -> None:
    headers = ("Package", "Requested", "Selected", "Reason")
    rows = [
        (d.package_id, d.requested, d.selected, d.reason)
        for d in decisions
    ]
    widths = [
        max(len(headers[i]), *(len(row[i]) for row in rows))
        for i in range(4)
    ]

    def fmt(row: tuple[str, str, str, str]) -> str:
        return (
            f"{row[0]:<{widths[0]}}  {row[1]:<{widths[1]}}  "
            f"{row[2]:<{widths[2]}}  {row[3]}"
        )

    print(fmt(headers))
    print(fmt(tuple("-" * w for w in widths)))
    for row in rows:
        print(fmt(row))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Update central package versions for the repo target framework."
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write selected versions to Directory.Packages.props.",
    )
    args = parser.parse_args()

    target_tfm = discover_target_framework()
    content, pins = read_package_pins()

    decisions: list[VersionDecision] = []
    version_cache: dict[str, list[str]] = {}

    for pin in pins:
        if pin.package_id not in version_cache:
            version_cache[pin.package_id] = fetch_all_versions(pin.package_id)
        decisions.append(
            select_version(pin, target_tfm, version_cache[pin.package_id])
        )

    print(f"Target framework: {target_tfm}")
    print()
    print_table(decisions)

    changes = [d for d in decisions if d.selected != d.requested]
    if not changes:
        print()
        print("No package version changes selected.")
        return 0

    print()
    print(f"{len(changes)} package(s) would change.")
    if not args.apply:
        print("Re-run with --apply to write Directory.Packages.props.")
        return 0

    updated = apply_decisions(content, decisions)
    PACKAGES_PROPS.write_text(updated, encoding="utf-8")
    print(f"Updated {PACKAGES_PROPS}.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(1) from error