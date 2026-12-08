#!/usr/bin/env python
"""Run the public RSS hygiene gates.

This wrapper keeps the routine public-surface check in one command:

1. Baseline sync in check mode, including acceptance runner and coverage proof.
2. Public contact/license-header consistency.
3. Claim-tag fidelity floor.
4. Reverse Pact-code map freshness.
5. Generated Project Status freshness.
6. Tracked section-sign references resolve to the Pact or an explicitly named
   external legal instrument.
7. External provenance/name hygiene scan over content and filenames, with
   explicit intentional-hit allowlists.
8. Workflow-callsign leak scan (scoped markdown) with its own allowlist.

Usage:
    python tools/crucible/check_public_hygiene.py
"""
from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

if __package__:
    from .build_input_scope import InputScopeError, tracked_inputs
else:
    from build_input_scope import InputScopeError, tracked_inputs


REPO_ROOT = Path(__file__).resolve().parents[2]

PUBLIC_AGENT_ENTRYPOINT_FILES = (
    "AGENTS.md",
    "CLAUDE.md",
    "GEMINI.md",
)

EXTERNAL_PROVENANCE_NAME_TERMS = (
    "Clau" + "de",
    "Chat" + "GPT",
    "Gem" + "ini",
    "Gr" + "ok",
    "Co" + "pilot",
    "Open" + "AI",
    "Anth" + "ropic",
    "Anti" + "gravity",
    "Google Gener" + "ative",
    "Created by Go" + "ogle",
    "C2" + "PA",
)


@dataclass(frozen=True)
class AllowedProvenanceNameHit:
    path: str
    reason: str
    line_contains: tuple[str, ...] = ()
    line_numbers: tuple[int, ...] = ()

    def matches(self, path: str, line_number: int, line: str) -> bool:
        if path != self.path:
            return False
        if self.line_numbers and line_number not in self.line_numbers:
            return False
        if self.line_contains and not all(token in line for token in self.line_contains):
            return False
        return True


ALLOWED_PROVENANCE_NAME_HITS = (
    AllowedProvenanceNameHit(
        "pact/pact_section3_execution_law.md",
        "Pact documents intentional external-name filtering behavior.",
        line_contains=("External name filtering",),
    ),
    AllowedProvenanceNameHit(
        "src/rss/core/config.py",
        "Configuration constant defines external names to redact.",
        line_contains=("Co" + "pilot",),
    ),
    AllowedProvenanceNameHit(
        "tests/test_core_runtime.py",
        "Intentional external-name sanitizer fixture.",
        line_contains=("Chat" + "GPT",),
    ),
    AllowedProvenanceNameHit(
        "tests/test_core_runtime.py",
        "Intentional external-name sanitizer fixture.",
        line_contains=("Clau" + "de", "Gem" + "ini"),
    ),
    AllowedProvenanceNameHit(
        "tests/test_governance_seats.py",
        "Intentional amendment-attribution fixture.",
        line_contains=("reviewer=", "Chat" + "GPT"),
    ),
    AllowedProvenanceNameHit(
        "tests/test_governance_seats.py",
        "Intentional amendment-attribution fixture.",
        line_contains=("reviewer ==", "Chat" + "GPT"),
    ),
)

# These loader names are fixed by their consuming tools. Their filenames are an
# explicit narrow exception to tool-neutral public naming; their contents remain
# subject to the normal provenance/name and callsign scans.
ALLOWED_PROVENANCE_NAME_PATHS = {
    "CLAUDE.md": "Protocol-required loader filename.",
    "GEMINI.md": "Protocol-required loader filename.",
}


# ---- Workflow-callsign leak guard (scoped) --------------------------------------------
# Callsigns are public Taproot method provenance, but they must not leak into
# tracked RSS product or Pact docs (the "agnostic promotion boundary"). T-0 is
# intentionally excluded: it is the constitutional sovereign term and appears
# legitimately across the Pact and public docs.
CALLSIGN_TERMS = ("A" + "GIDE", "A" + "G", "G" + "M", "C" + "L", "C" + "X", "C" + "R")

# Scoped surface: tracked *markdown* docs most at risk of leaking a callsign. Code (src/,
# tests/, lab/) and built HTML/asset output are skipped on purpose — the short operational
# labels are high false-positive substrings there (e.g. base64 image blobs
# in generated HTML). Unambiguous external names are already covered for all files by the
# provenance scan above.
CALLSIGN_SCAN_DIRS = ("docs/", "pact/")
CALLSIGN_SCAN_TOPLEVEL_FILES = (
    *PUBLIC_AGENT_ENTRYPOINT_FILES,
    "README.md",
    "CHANGELOG.md",
    "ROADMAP.md",
    "CONTRIBUTING.md",
    "THREAT_MODEL.md",
    "TRUTH_REGISTER.md",
    "CLAIM_DISCIPLINE.md",
)

# Keep general exceptions separate from the exact operational lines below.
ALLOWED_CALLSIGN_HITS: tuple[AllowedProvenanceNameHit, ...] = ()


# Operational identifiers approved for the Crucible checkpoint, 2026-12-08.
# Each hash binds one exact UTF-8 line without its terminator. Line numbers
# are review hints only. An edit, appended identifier or different path must
# be reviewed again. Never rebaseline these entries from scanner output.
CRUCIBLE_OPERATIONAL_LINES = {
    # Step ownership and Activity proposal authority
    "ROADMAP.md": {
        "cc18c1c1d679c0b753b61259604312a41b8953445487b7f8b64cce56c32e2b50",  # L259
        "cc84caf2815b3713bd874ec2c2a2f3a68f059d056b4233a1f09c82bbf907551f",  # L260
        "f5274ded28ca1b5ea26fa5b05d9521998d1a626733a46aef575f45c7dd754884",  # L279
    },
    # Relay roles and host hook documentation
    "docs/SIGIL_CRUCIBLE.md": {
        "8cff0213a96d5c97523f2a30d5e6baff84bcf61edd55bd6d4bc9eefd8abe3d17",  # L13
        "6b017ad96f5a43faa39d664d04cdff7d82e85f0e95db97bbbdd69a7fb3081e5a",  # L16
        "26fc4133e01500d2d5f55c34242a640433fa3cf2ed3aca0ec85326b17d3cf09e",  # L23
        "1761b0829b1bf3513dbdd42b0ce3244432d09f2701989e051ef9a877c5c80ad1",  # L24
        "c0ab3f06ee6fe07f68fbe91cd57f8bd325e0972b4c6ae490579ade427cc47a87",  # L363
        "98f1865f7fe250c882d1b1ee839afb0d77014e3c34bfd9f126c78e532baeb902",  # L373
    },
    # Board instructions, pickup and return configuration, review families
    "docs/TESTING.md": {
        "96e8f04b69a90a3e76c143eac0259a8e8a50fc9591df947bf1cf4e4d68259215",  # L2701
        "772f430ddf79aacc2be0807b2c0aef578031592e038577936fbe6dbe1f2f5ca8",  # L2702
        "bbfbda7666c76642107216a4068ba31539552af0ac81c6c089656f8f4864ab85",  # L2704
        "16bf288c1a2c0bf8ff861bebfc8fdb42e3a933f5a3db0c8ed8acc2fc09aad184",  # L2709
        "7832943cff1d019fbdb7be487f604ea49f3ce58ecde7eec7293659eba5c17d8b",  # L2711
        "d9b99666d221d5a2a655e2b9f120ee3df963e49e0768583e560913ec7b4655be",  # L2732
        "dae3fc4c811917ebf658f13153f5de24b17817eeff7fe7df922961d7f4162ae1",  # L2738
        "904d9d381d7b6a6bd33cc58f863a3f49feafcc1b6a7214b466d00569712287ed",  # L2750
        "a88a0641ab1e2049b302bf55013cc0c7f9e41d8541bfdf1fbe1e8415de4ce6b6",  # L2758
        "af3ea0abcee38d0f611a1a14b68350fd03b42275a6c3d51287b52119b07751d4",  # L2760
        "94ef3ed533c5e9403ad88c207bab4d259145bf9a06ee53176fded2e8f4a81175",  # L2764
        "c98ada9299d7f0274eb4df397e7be1f0d1f4732cae55b413c5a8608ed9d6f3f9",  # L2773
        "196bc578050fd6356c4faf5740289c9ce90b3e82ec0bef173cd0a1bc3e50b546",  # L2822
        "ed45d9523ae4987518b840f2145f17275f458da6bab972178e71800ee5d7bbe3",  # L2823
        "d21ef956b5ceb0e5412589091679484bbad67bab150f4010dfc316d58ffce049",  # L2844
        "56418e998bbdb8f4c2947930ca6683434183c01e50dd19a2dcf2b2ac177bcb94",  # L2845
        "0f01a63bcaf0558429780bf386bc628fd06c3cd5146da18d00aab352a8e28ccf",  # L2851
        "67b85bdf223c642920fa10308bd788f217fcbd8315d39964bf3d90d350158ace",  # L2852
        "688da3f6c51038cb20bfab82235936db7cde5f4109c5a52cc0e17ac960720a05",  # L2853
        "9669532962d45f7c1bab31d0a0ae12befcb547043137f6c1b8f7a72e819e11c7",  # L2854
        "f88d4998a4ec7cc8bc4189cc174b0047ff2f6ff52fcef6791faf32516bc69cc4",  # L2857
        "029c07e47f6d891cf3b5a233c648052eba0bf3a50261e6bd1bb4d93f0863678b",  # L2865
        "2c7082bb3598476e8162f624a114d02e2bdc12f7b2d8bee9972001afb5858c51",  # L2869
        "4ddbdfe9a5428112f866a1e194f92f9d2082806397ee3168464e7eecfceb85c3",  # L2871
        "857fe62cb1dbc6c82ce1880b0ffd70fae956143b826b69465f1010c515e0d70e",  # L2876
        "bde8c4ba2baaa648198e9a6d33ac314476772dbdaa530a6c0605b32c88a9fe9b",  # L2882
        "60fba1d4a007bfd09210f00b1bfd072aed9452e20bbcb6c49bca8e8c769bc3be",  # L2884
        "0c954f4b599ae2a1158d747d25ed9c04e2dc84741ff8381ca55c2c671631c8ea",  # L2894
        "c78e9c5a22b353e6f4a3e5adcfeb4eda67a8adab67fafcf73f484fee3ea4a4b2",  # L2897
        "1d5439e8bf3b9db0616e96fe899596899f94d149b0d295ae78b65bca61f1645d",  # L2900
        "9d3c8abaabd6ebb6f2f907494e8e5ef3ce9109e3ab07ede6a9bd653f8327b0c7",  # L2901
        "50b76ce45d6a77c727f27978ac34c98124b9bb8068584540cf759d7a157fb14e",  # L3315
    },
    # Activity roles and example commands
    "docs/proposals/BUILD_13_ACTIVITY.md": {
        "1d0c60b0e230a9a9d2d066ec6e6797ef1f3341e717bd93bf4df1909234448c61",  # L3
        "6a12d9a4d363be98c59f05deafa91995cf48e14600ce4f6357894af003b223f6",  # L8
        "d4ba444884ee315a07f45b33fc728f6175ce97afe8b1b0dc82c26ec9ed3485ad",  # L38
        "e18211392f234fe308c0accd7dabf3d004156a3295df40e670ec786ca4486569",  # L43
        "26451dea156182181d31cf98169f2433b9b6196054073526d2161689481eba52",  # L51
        "3b4f8ae4fae0461f52f0c090b22824bb0f91255da0bc0773e2f86125c8c514b7",  # L53
        "cfd5f03e595eece7445957aa519a78722b90f99f4fbbe9eb280f8167ef33b829",  # L61
        "30fa195ef98e62e4c8dfbfec35840130a38ba6c3a635db2b815a945a7cd1e331",  # L76
        "333edfbbd72bf6eccaa76b1d9ab2b6139a4a8491ff8873bbae9aebb680c5b5ac",  # L78
        "1a16a6da8da6b344732e96e7037fdf34c8a176159b5d67ea357d124fe69490e5",  # L79
        "cde29d979534c6cc7fe78d81a96574cd2acb0a21710a123fa743ac9dabd24bd7",  # L118
    },
    # Pickup isolation fixture
    "tests/crucible/test_cl_inbox_watch.py": {
        "6cc44bb689a4116357b62d150ec1ee29bcb5561d7dd4343d7d59dd42a45443f2",  # L1
    },
    # Independent family fixtures
    "tests/crucible/test_crucible_decisions.py": {
        "57efd64718d85a4482c5a6363d6866e533fe6deb7a02fdcaa726905afcfbdaeb",  # L36
        "fb0beaa637c6a2747102020f60600350cb452d02e718a00e34f28c274433c3e3",  # L69
    },
    # Decision fixture
    "tests/crucible/test_crucible_editor.py": {
        "9b8e2cbc180362a5200fe9eee757ef904af874915e8fcb16a0b6d24c09dae9bf",  # L258
    },
    # Session selection fixture
    "tests/crucible/test_destinations.py": {
        "5221aa94ca1e217d1a271e3d72623e9d735b6783e1fb0ad31accec21ba2c397c",  # L1
    },
    # Review fixture
    "tests/crucible/test_document_lifecycle.py": {
        "96d1fcd594b5a08e3f581a9d277e0c3f7dee233b6649b9eb4ef70114d27a5d98",  # L55
    },
    # Host executable fixture
    "tests/crucible/test_gk_route.py": {
        "1a61ce8223d0d0b00a3d78ec25d25d25d95b8ba70c040e75fb020374e2bc495c",  # L20
    },
    # Board app labels and return route assertions
    "tests/crucible/test_relay_board.cjs": {
        "cbc1145c9f7255092ac69f15717abee99fb5dd105b924e13f7f13f596521de0a",  # L58
        "e737b1c7ab26d2d76f4943fab8b2fc9bcb499251edae8ebaadf4848a5789f356",  # L61
    },
    # Host session validation and usage
    "tools/crucible/cl_inbox_watch.py": {
        "e5992b448eea43f9d21e77de54ac596d9ef2d15fa6ebb705f1fabec28c5185d2",  # L1
        "13d70a70d647fcfe7e3eb7429060effab6dc8b9f6e042240331eae3df82b661c",  # L36
        "588e501fbc3bdcf91364cba13af48da0141de99641d400207b5d5ec13d7558b8",  # L121
    },
    # Review family enumeration
    "tools/crucible/decision_records.py": {
        "2aceadd6b7d5090dc825796ca0dd5eaa4da4a87b49e77e3eb6215f39a55beaec",  # L270
    },
    # Session store and routing instructions
    "tools/crucible/destinations.py": {
        "fcd3ff5f02842ff624a6f3f49201c88dc2fe79ab01d00242d6a5e4e6ad874e54",  # L1
        "1ab1bfe1b83984917be0bfcafac5f61acf3cabdea68bb248bf8ef78e6b7a433b",  # L18
        "fb54d8a1c2e62248dd1c88b868df3d28abab299f01242d10931c13a8f680986a",  # L34
        "5b8df75799839d884010f322a013a8d362b5a3a15729ad3f069c45b0e7b71dc1",  # L58
        "7247fa1f5d49b87a2f7552d72796e52e5977f2b7fdbc87a9a96733466eec2741",  # L77
        "a400d512c0d629a89e82b074b318592cfa660fd1895552306501852d4f98b445",  # L92
    },
    # Attended host preflight and diagnostic
    "tools/crucible/gk_route.py": {
        "eefc0ebe4a447df351322bd05c4a2f0c8c5593a12140a00d6e3d81ca728f7f74",  # L1
        "d1dbef6ed7de135927155404b96f5d17d96c4533a1f037f0c803419337e7314d",  # L135
    },
    # Advisory lane label
    "tools/crucible/relay_desk.py": {
        "a24520ca5b6a4e99c66703f74bfcfd035a6ef22e2b20873f3a63c154df1f2561",  # L23
    },
    # Decision form family choices
    "tools/crucible/web/app.js": {
        "32c6d4cbeb0c00ce6a6310d63c294b3dc36fce76686d6427ca23851a794e239c",  # L340
    },
    # Peer app labels and routing guidance
    "tools/crucible/web/board.js": {
        "8cdcc56beacd3b30516d174b81f1f9319b6b15585e0a0666cc6f90947580c125",  # L87
        "ab18819c85288e45228748dcd0c0ea33e4b6a9f71ccdcc939c33a372e1f341ba",  # L106
        "8dc1f4fc2a2fbbcfe33d9cc082114583b19e4d2b3a2ac59aeed96aa6043ed125",  # L113
        "cc53dfa95f88b7cd447c643410fc232faac8a87d5286b5a9e9854c4ebd565dae",  # L114
    },
    # Host references and setup prompt
    "tools/crucible/web/destinations.js": {
        "e350d4068ed7c069f123955b5176bf42dd821e147b0a5538d8827584e5965bc9",  # L21
        "0541acc1abcc7dec8a250f385b5658a59342b676bea13004a48fb63c99a2124a",  # L22
        "bd53f10c2544d9a470b3967f62d5c06b13bb95c014a3d20239da235892d9d19b",  # L24
        "b5c35f54f5d4ac36bf7434d793663ddcbd9a9f0cd2e618b6cf1019592648f13a",  # L61
    },
    # IDE destination label
    "tools/crucible/web/inbox.js": {
        "f47f32af8f5411d9f63c665849f30aec07df86b6994f2eae3d2c562597381748",  # L130
    },
    # Session mismatch error
    "tools/crucible/workbench_server.py": {
        "aa25237e51ed2cc686eaa436ada9880e6e1e5fc73eda7848940bc5b6c7a586ac",  # L116
    },
}


def operational_line(path: str, line: str) -> bool:
    allowed = CRUCIBLE_OPERATIONAL_LINES.get(path)
    return bool(allowed and hashlib.sha256(line.encode("utf-8")).hexdigest() in allowed)


def run_step(label: str, command: list[str]) -> int:
    print(f"\n== {label} ==", flush=True)
    result = subprocess.run(command, cwd=REPO_ROOT)
    if result.returncode != 0:
        print(f"{label} failed with exit code {result.returncode}")
    return result.returncode


def public_candidate_files() -> list[Path]:
    return tracked_inputs(
        REPO_ROOT,
        lambda relative: not relative.as_posix().startswith(
            ("local/", ".git/", "demo_artifacts/")
        ),
        candidate_paths=PUBLIC_AGENT_ENTRYPOINT_FILES,
    )


def is_allowed_provenance_name_hit(path: str, line_number: int, line: str) -> bool:
    return operational_line(path, line) or any(hit.matches(path, line_number, line) for hit in ALLOWED_PROVENANCE_NAME_HITS)


def provenance_name_hygiene_scan() -> int:
    print("\n== External provenance/name hygiene scan ==", flush=True)
    pattern = re.compile("|".join(re.escape(term) for term in EXTERNAL_PROVENANCE_NAME_TERMS))
    path_pattern = re.compile(
        "|".join(re.escape(term) for term in EXTERNAL_PROVENANCE_NAME_TERMS),
        re.IGNORECASE,
    )
    unexpected: list[str] = []
    allowed_count = 0
    allowed_path_count = 0

    try:
        paths = public_candidate_files()
    except InputScopeError as exc:
        print(f"Public input selection failed: {exc}", file=sys.stderr)
        return 1
    for path in paths:
        rel = path.relative_to(REPO_ROOT).as_posix()
        if path_pattern.search(rel):
            if rel in ALLOWED_PROVENANCE_NAME_PATHS:
                allowed_path_count += 1
            else:
                unexpected.append(f"{rel}: external provenance/name in public filename")
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            unexpected.append(f"{rel}: unable to read file: {exc}")
            continue
        for index, line in enumerate(text.splitlines(), start=1):
            if not pattern.search(line):
                continue
            if is_allowed_provenance_name_hit(rel, index, line):
                allowed_count += 1
                continue
            unexpected.append(f"{rel}:{index}: {line.strip()}")

    if unexpected:
        print("Unexpected external provenance/name hygiene hits:")
        for hit in unexpected:
            print(f"  - {hit}")
        return 1

    print(
        "External provenance/name hygiene scan passed "
        f"({allowed_count} intentional content hits, "
        f"{allowed_path_count} protocol-required filename hits allowed)."
    )
    return 0


def callsign_scan_files() -> list[Path]:
    files: list[Path] = []
    for path in public_candidate_files():
        rel = path.relative_to(REPO_ROOT).as_posix()
        if not rel or not rel.endswith(".md"):
            continue
        if rel.startswith(CALLSIGN_SCAN_DIRS) or rel in CALLSIGN_SCAN_TOPLEVEL_FILES:
            files.append(path)
    return files


def is_allowed_callsign_hit(path: str, line_number: int, line: str) -> bool:
    return operational_line(path, line) or any(hit.matches(path, line_number, line) for hit in ALLOWED_CALLSIGN_HITS)


def callsign_leak_scan() -> int:
    print("\n== Workflow-callsign leak scan (scoped markdown) ==", flush=True)
    pattern = re.compile(r"\b(" + "|".join(CALLSIGN_TERMS) + r")\b")
    unexpected: list[str] = []
    allowed_count = 0

    try:
        paths = callsign_scan_files()
    except InputScopeError as exc:
        print(f"Public input selection failed: {exc}", file=sys.stderr)
        return 1
    for path in paths:
        rel = path.relative_to(REPO_ROOT).as_posix()
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            unexpected.append(f"{rel}: unable to read file: {exc}")
            continue
        for index, line in enumerate(text.splitlines(), start=1):
            if not pattern.search(line):
                continue
            if is_allowed_callsign_hit(rel, index, line):
                allowed_count += 1
                continue
            unexpected.append(f"{rel}:{index}: {line.strip()}")

    if unexpected:
        print("Unexpected workflow-callsign hits (strip before this lands in tracked/public docs):")
        for hit in unexpected:
            print(f"  - {hit}")
        return 1

    print(f"Workflow-callsign leak scan passed ({allowed_count} intentional hits allowed).")
    return 0


def main() -> int:
    steps = [
        (
            "Baseline sync gate",
            [sys.executable, "tools/crucible/sync_baseline.py", "--check", "--require-clean"],
        ),
        (
            "Contact surface gate",
            [sys.executable, "tools/crucible/check_contact_surface.py"],
        ),
        (
            "Claim fidelity floor gate",
            [sys.executable, "tools/crucible/build_claim_matrix.py", "--floor-only"],
        ),
        (
            "Reverse Pact-code map gate",
            [sys.executable, "tools/crucible/build_pact_code_map.py", "--check"],
        ),
        (
            "Project Status gate",
            [
                sys.executable,
                "tools/crucible/build_project_status.py",
                "--check",
                "--assume-gates-passed",
            ],
        ),
        (
            "Tracked Pact-section resolver gate",
            [sys.executable, "tools/crucible/resolve_pact_sections.py", "--check"],
        ),
    ]

    failures = 0
    for label, command in steps:
        if run_step(label, command) != 0:
            failures += 1

    if provenance_name_hygiene_scan() != 0:
        failures += 1

    if callsign_leak_scan() != 0:
        failures += 1

    if failures:
        print(f"\nPublic hygiene failed: {failures} gate(s) failed.")
        return 1

    print("\nPublic hygiene passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
