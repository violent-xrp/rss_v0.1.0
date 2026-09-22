"""Static proof/requirement accounting; never imports or executes proof sources.

Licensed under AGPLv3; see LICENSE/LICENSE_INDEX.md.
Copyright (c) 2025-2026 Christain Robert Rose.
Contact: christain@rosesigilsystems.com (Subject: "RSS Commercial License")

The catalog is reviewed expectations, not an execution registry. Tracked-input
validation is cooperative, not a snapshot lock, sandbox or authentication.
"""
from __future__ import annotations

import ast
import hashlib
import io
import json
import re
import tokenize
from pathlib import Path, PurePosixPath

from tools.crucible.build_input_scope import InputScopeError, tracked_inputs

BEGIN = "<!-- BEGIN PROOF INVENTORY: 1 -->"
END = "<!-- END PROOF INVENTORY: 1 -->"
CATALOG = "tests/proof_requirements.json"
REGISTRY = "tests/test_all.py"
SECTION = re.compile(r"§(?:[0-9]+(?:\.[0-9]+)*|[A-Z]-[0-9]+)")
REQUIREMENT = re.compile(r"[A-Z][A-Z0-9-]*::[a-z][a-z0-9-]*")
SUMMARY_KEYS = {
    "registered_functions", "pact_tagged_registered_proofs", "pact_tags",
    "pact_sections", "non_pact_tagged_registered_proofs", "mixed_proofs",
    "architecture_only_proofs", "standalone_suites", "standalone_methods",
}


class InventoryError(ValueError):
    """A source, expectation, or generated inventory cannot be reconciled."""


def _fail(where, message):
    raise InventoryError(f"{where}: {message}")


def _keys(value, expected, where):
    if not isinstance(value, dict) or set(value) != set(expected):
        _fail(where, "missing or unknown schema fields")


def _text(value, where):
    if not isinstance(value, str) or not value.strip() or "\x00" in value:
        _fail(where, "expected nonempty text")
    return value


def _relative(value, where):
    _text(value, where)
    path = PurePosixPath(value)
    if (path.is_absolute() or path.as_posix() != value or "\\" in value
            or ":" in value or any(p in ("", ".", "..") for p in value.split("/"))):
        _fail(where, "expected repository-relative POSIX path")
    return path


def _identity(value, where, *, method=False):
    _text(value, where)
    if value.count("::") != 1:
        _fail(where, "invalid source identity")
    path, symbol = value.split("::")
    rel = _relative(path, where)
    names = symbol.split(".")
    if rel.suffix != ".py" or not all(n.isidentifier() for n in names):
        _fail(where, "invalid Python source identity")
    if len(names) != (2 if method else 1):
        _fail(where, "unsupported qualified symbol")
    return path, symbol


def _unique_strings(value, where):
    if not isinstance(value, list):
        _fail(where, "expected list")
    for item in value:
        _text(item, where)
    if len(set(value)) != len(value):
        _fail(where, "duplicate entries")
    return value


def _groups(value, where):
    if not isinstance(value, list):
        _fail(where, "expected Pact tag groups")
    normalized = []
    for group in value:
        _unique_strings(group, where)
        if not group or any(not SECTION.fullmatch(s) for s in group):
            _fail(where, "invalid or empty Pact section group")
        normalized.append(sorted(group))
    if len({tuple(g) for g in normalized}) != len(normalized):
        _fail(where, "duplicate Pact tag groups")
    return sorted(normalized)


def _references(value, requirements, where):
    _unique_strings(value, where)
    for name in value:
        if name not in requirements:
            _fail(where, f"unknown requirement {name}")
    return sorted(value)


def _definitions(value):
    if not isinstance(value, dict):
        _fail("requirements", "expected object")
    for name, definition in value.items():
        if not REQUIREMENT.fullmatch(name):
            _fail("requirements", f"invalid requirement ID {name}")
        _keys(definition, {"kind", "component_scope", "owner", "statement"}, name)
        if definition["kind"] not in {"architecture", "development", "integration"}:
            _fail(name, "unsupported requirement kind")
        scope = _unique_strings(definition["component_scope"], name)
        if not scope or any(s not in {"kernel", "crucible", "operator", "demo", "operator-demo", "integration"} for s in scope):
            _fail(name, "invalid component scope")
        owner = _text(definition["owner"], name)
        if owner.count("#") != 1:
            _fail(name, "owner must identify a document and heading")
        path, anchor = owner.split("#")
        if _relative(path, name).suffix != ".md" or not anchor or any(c.isspace() for c in anchor):
            _fail(name, "invalid owner link")
        _text(definition["statement"], name)


def _json(text, where):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                _fail(where, f"duplicate JSON key {key}")
            result[key] = value
        return result
    try:
        return json.loads(text, object_pairs_hook=pairs,
                          parse_constant=lambda value: _fail(where, f"invalid JSON constant {value}"))
    except (ValueError, TypeError) as exc:
        if isinstance(exc, InventoryError):
            raise
        _fail(where, f"invalid JSON: {exc}")


def _catalog(text):
    result = _json(text, CATALOG)
    _keys(result, {"schema_version", "requirements", "registered", "standalone_suites"}, CATALOG)
    if type(result["schema_version"]) is not int or result["schema_version"] != 1:
        _fail(CATALOG, "unsupported schema version")
    _definitions(result["requirements"])
    for key in ("registered", "standalone_suites"):
        if not isinstance(result[key], dict):
            _fail(CATALOG, f"{key} must be an object")
    for identity, expected in result["registered"].items():
        _identity(identity, CATALOG)
        _keys(expected, {"pact_claims", "requirements"}, identity)
        expected["pact_claims"] = _groups(expected["pact_claims"], identity)
        expected["requirements"] = _references(expected["requirements"], result["requirements"], identity)
        if not expected["pact_claims"] and not expected["requirements"]:
            _fail(identity, "proof has no owned requirement")
    for identity, suite in result["standalone_suites"].items():
        _identity(identity, CATALOG)
        _keys(suite, {"methods", "requirements"}, identity)
        methods = _unique_strings(suite["methods"], identity)
        if not methods or any(not m.isidentifier() or not m.startswith("test_") for m in methods):
            _fail(identity, "invalid standalone method names")
        suite["requirements"] = _references(suite["requirements"], result["requirements"], identity)
        if not suite["requirements"]:
            _fail(identity, "standalone suite has no owned requirement")
    return result


def _headings(text):
    """GitHub-style ATX heading slugs, including repeated-heading suffixes."""
    result, counts = set(), {}
    fence = None
    for line in text.splitlines():
        match = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if match:
            run, tail = match.groups()
            if fence is None:
                fence = run
            elif run[0] == fence[0] and len(run) >= len(fence) and not tail.strip():
                fence = None
            continue
        if fence:
            continue
        match = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        if match:
            slug = re.sub(r"[^\w\- ]", "", match.group(1).lower()).replace(" ", "-")
            count = counts.get(slug, 0)
            counts[slug] = count + 1
            result.add(slug if count == 0 else f"{slug}-{count}")
    return result


def _pact_sections(text):
    result = set()
    for line in text.splitlines():
        match = re.match(r"^\s*#{1,6}\s+(?:\*{1,2})?(?:SECTION\s+)?(?:§)?(\d+(?:\.\d+)*|[A-Z]-\d+)\b", line, re.I)
        if match:
            result.add("§" + match.group(1))
    return result


def _parse_module(text, relative):
    try:
        tree = ast.parse(text, filename=relative)
        comments = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (SyntaxError, tokenize.TokenError, IndentationError) as exc:
        _fail(relative, f"cannot parse proof source: {exc}")
    functions, suites = {}, {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "load_tests":
            _fail(f"{relative}:{node.lineno}", "unsupported dynamic standalone discovery")
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            if node.name in functions or isinstance(node, ast.AsyncFunctionDef) or node.decorator_list:
                _fail(f"{relative}:{node.lineno}", "duplicate or unsupported proof definition")
            functions[node.name] = node
        if isinstance(node, ast.ClassDef):
            methods = [n for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test_")]
            if not methods:
                if node.bases:
                    _fail(f"{relative}:{node.lineno}", "unsupported inherited standalone discovery")
                continue
            if (len(node.bases) != 1 or ast.unparse(node.bases[0]) != "unittest.TestCase"
                    or node.decorator_list or node.keywords or node.name in suites):
                _fail(f"{relative}:{node.lineno}", "unsupported or duplicate standalone class")
            names = [m.name for m in methods]
            def supported_skip(decorator):
                return (isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Attribute)
                        and isinstance(decorator.func.value, ast.Name) and decorator.func.value.id == "unittest"
                        and decorator.func.attr in {"skip", "skipIf", "skipUnless"})
            if len(set(names)) != len(names) or any(isinstance(m, ast.AsyncFunctionDef)
                    or any(not supported_skip(d) for d in m.decorator_list) for m in methods):
                _fail(relative, "duplicate or unsupported standalone method")
            suites[node.name] = (node, methods)
    edges = {name: [] for name in functions}
    requirements = {name: [] for name in functions}
    for token in comments:
        if token.type != tokenize.COMMENT:
            continue
        match = re.match(r"#\s*(CLAIM|REQUIREMENT)\s*:\s*(.*)$", token.string)
        if not match:
            continue
        kind, body = match.groups()
        owners = [node for node in functions.values()
                  if node.lineno < token.start[0] <= node.end_lineno and token.start[1] > node.col_offset]
        if len(owners) != 1:
            _fail(f"{relative}:{token.start[0]}", "proof metadata outside an owning top-level test")
        owner = owners[0]
        if any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n is not owner
               and n.lineno <= token.start[0] <= n.end_lineno for n in ast.walk(owner)):
            _fail(f"{relative}:{token.start[0]}", "proof metadata inside nested definition")
        if kind == "CLAIM":
            sections = SECTION.findall(body)
            if not sections:
                _fail(relative, "CLAIM cites no Pact section")
            description = body.split("—", 1)[-1].strip()
            edges[owner.name].append((sorted(sections), description))
        else:
            if not REQUIREMENT.fullmatch(body.strip()):
                _fail(relative, "invalid REQUIREMENT annotation")
            requirements[owner.name].append(body.strip())
    proofs = {}
    for name, node in functions.items():
        if not any(isinstance(n, ast.Assert) or (isinstance(n, ast.Call)
                   and ((isinstance(n.func, ast.Name) and n.func.id in {"check", "raises", "assertRaises"})
                        or (isinstance(n.func, ast.Attribute) and n.func.attr in {"check", "raises", "assertRaises"})))
                   for n in ast.walk(node)):
            _fail(f"{relative}::{name}:{node.lineno}", "vacuous proof contains no assertion call")
        pairs = sorted(edges[name])
        groups = _groups([g for g, _ in pairs], relative)
        _unique_strings(requirements[name], relative)
        proofs[name] = {"identity": f"{relative}::{name}", "line": node.lineno,
                        "pact_claims": groups, "claim_descriptions": [d for _, d in pairs],
                        "requirements": sorted(requirements[name])}
    return tree, proofs, suites


def _registry(tree, proofs_by_path):
    assignments = [n for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == "TESTS" and isinstance(n.ctx, ast.Store)]
    declarations = [n for n in tree.body if isinstance(n, ast.Assign) and len(n.targets) == 1
                    and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "TESTS"]
    if len(assignments) != 1 or len(declarations) != 1 or not isinstance(declarations[0].value, ast.List):
        _fail(REGISTRY, "require exactly one literal TESTS list")
    parents = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id == "TESTS" and isinstance(node.ctx, ast.Load):
            parent = parents.get(node)
            if not (isinstance(parent, ast.Call) and node in parent.args
                    and isinstance(parent.func, ast.Attribute) and parent.func.attr == "run_tests"):
                _fail(REGISTRY, "unsupported dynamic TESTS use")
    imports, duplicate_imports = {}, set()
    shadowed = set()
    for node in tree.body:
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                local = alias.asname or alias.name
                if local in imports:
                    duplicate_imports.add(local)
                imports[local] = (node.module, node.level, alias.name)
        elif not (node is declarations[0]):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                shadowed.add(node.name)
            else:
                shadowed.update(n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store))
    result = []
    for item in declarations[0].value.elts:
        if not isinstance(item, ast.Name) or item.id not in imports or item.id in duplicate_imports | shadowed:
            _fail(REGISTRY, "unresolved, shadowed or unsupported registered proof")
        module, level, name = imports[item.id]
        if level or not module or not all(p.isidentifier() for p in module.split(".")) or not name.isidentifier():
            _fail(REGISTRY, "unsupported registry import")
        path = "tests/" + module.replace(".", "/") + ".py"
        if path not in proofs_by_path or name not in proofs_by_path[path]:
            _fail(REGISTRY, f"registered source cannot resolve: {path}::{name}")
        result.append(proofs_by_path[path][name])
    identities = [p["identity"] for p in result]
    if len(set(identities)) != len(identities):
        _fail(REGISTRY, "duplicate registered identity through imports or aliases")
    if not result:
        _fail(REGISTRY, "empty canonical registry")
    return result


def _summary(registered, suites, requirements):
    pact = [r for r in registered if r["pact_claims"]]
    non_pact = [r for r in registered if r["requirements"]]
    return {
        "registered_functions": len(registered),
        "pact_tagged_registered_proofs": len(pact),
        "pact_tags": sum(len(r["pact_claims"]) for r in registered),
        "pact_sections": len({s for r in registered for g in r["pact_claims"] for s in g}),
        "non_pact_tagged_registered_proofs": len(non_pact),
        "mixed_proofs": sum(bool(r["pact_claims"] and r["requirements"]) for r in registered),
        "architecture_only_proofs": sum(bool(not r["pact_claims"] and any(
            requirements[name]["kind"] == "architecture" for name in r["requirements"])) for r in registered),
        "standalone_suites": len(suites),
        "standalone_methods": sum(len(s["methods"]) for s in suites),
    }


def collect_inventory(repo_root, *, selector=None):
    """Read one complete validated selection; selector is the existing caller seam.

    A caller-supplied selector must implement build_input_scope.tracked_inputs.
    No caller-supplied paths bypass selection. Owner headings are validated but
    mutable owner documents are not hash-bound, avoiding a sync/matrix cycle.
    """
    root = Path(repo_root).absolute()
    select = tracked_inputs if selector is None else selector
    def eligible(p):
        return (p.as_posix() == CATALOG or p.suffix == ".md"
                or (p.parts[0] in {"tests", "docs"} and p.name.startswith("test_") and p.suffix == ".py"))
    try:
        selected = select(root, eligible, candidate_paths=(CATALOG, REGISTRY))
        paths = {p.relative_to(root).as_posix(): p for p in selected}
        for mandatory in (CATALOG, REGISTRY):
            if mandatory not in paths:
                _fail(mandatory, "mandatory tracked accounting input missing")
        contents, hashes = {}, {}
        for relative, path in paths.items():
            data = path.read_bytes()
            contents[relative] = data.decode("utf-8-sig")
            if relative == CATALOG or path.suffix == ".py" or relative.startswith("pact/"):
                hashes[relative] = hashlib.sha256(data).hexdigest()
        catalog = _catalog(contents[CATALOG])
        sections = set()
        for relative, text in contents.items():
            if relative.startswith("pact/") and relative.endswith(".md"):
                sections.update(_pact_sections(text))
        if not sections:
            _fail("pact", "no tracked Pact section headings")
        for name, definition in catalog["requirements"].items():
            path, heading = definition["owner"].split("#")
            if path not in contents or heading not in _headings(contents[path]):
                _fail(name, f"requirement owner cannot resolve: {definition['owner']}")
        proofs_by_path, suites = {}, {}
        registry_tree = None
        for relative, text in contents.items():
            if not relative.endswith(".py"):
                continue
            tree, proofs, classes = _parse_module(text, relative)
            if relative == REGISTRY:
                registry_tree = tree
                if proofs or classes:
                    _fail(REGISTRY, "registry must not define proof bodies")
            proofs_by_path[relative] = proofs
            for name, (node, methods) in classes.items():
                identity = f"{relative}::{name}"
                suites[identity] = {"identity": identity, "line": node.lineno,
                                    "methods": [{"name": n.name, "line": n.lineno} for n in methods]}
        registered = _registry(registry_tree, proofs_by_path)
        observed = {r["identity"] for r in registered}
        all_functions = {r["identity"] for proofs in proofs_by_path.values() for r in proofs.values()}
        if observed != all_functions:
            _fail("inventory", f"unclassified top-level proofs: {sorted(all_functions - observed)}")
        if observed != set(catalog["registered"]):
            _fail(CATALOG, "registered identity set differs from canonical registry")
        for proof in registered:
            expected = catalog["registered"][proof["identity"]]
            if proof["pact_claims"] != expected["pact_claims"] or proof["requirements"] != expected["requirements"]:
                _fail(proof["identity"], "observed requirement edges differ from reviewed expectations")
            for group in proof["pact_claims"]:
                for section in group:
                    if section not in sections:
                        _fail(proof["identity"], f"Pact section cannot resolve: {section}")
        if set(suites) != set(catalog["standalone_suites"]):
            _fail(CATALOG, "standalone suite set differs from discovered sources")
        for identity, suite in suites.items():
            expected = catalog["standalone_suites"][identity]
            if {m["name"] for m in suite["methods"]} != set(expected["methods"]):
                _fail(identity, "standalone method set differs from reviewed expectations")
            suite["requirements"] = expected["requirements"]
        ordered_suites = [suites[key] for key in sorted(suites)]
        record = {"schema_version": 1, "requirements": catalog["requirements"],
                  "registered": registered, "standalone_suites": ordered_suites,
                  "source_hashes": dict(sorted(hashes.items())),
                  "summary": _summary(registered, ordered_suites, catalog["requirements"])}
        _validate_record(record)
        return record
    except (OSError, UnicodeError, InputScopeError) as exc:
        raise InventoryError(f"accounting input failed: {exc}") from exc


def _validate_record(record):
    _keys(record, {"schema_version", "requirements", "registered", "standalone_suites", "source_hashes", "summary"}, "inventory record")
    if type(record["schema_version"]) is not int or record["schema_version"] != 1:
        _fail("inventory record", "unsupported schema version")
    _definitions(record["requirements"])
    if not isinstance(record["registered"], list) or not record["registered"] or not isinstance(record["standalone_suites"], list):
        _fail("inventory record", "invalid proof record lists")
    identities, required_paths = [], {REGISTRY, CATALOG}
    for proof in record["registered"]:
        _keys(proof, {"identity", "line", "pact_claims", "claim_descriptions", "requirements"}, "registered record")
        path, _ = _identity(proof["identity"], "registered record")
        identities.append(proof["identity"])
        required_paths.add(path)
        if type(proof["line"]) is not int or proof["line"] < 1:
            _fail(proof["identity"], "invalid definition line")
        if _groups(proof["pact_claims"], proof["identity"]) != proof["pact_claims"]:
            _fail(proof["identity"], "noncanonical Pact group order")
        descriptions = proof["claim_descriptions"]
        if not isinstance(descriptions, list) or len(descriptions) != len(proof["pact_claims"]) or any(not isinstance(s, str) for s in descriptions):
            _fail(proof["identity"], "invalid claim descriptions")
        _references(proof["requirements"], record["requirements"], proof["identity"])
        if not proof["pact_claims"] and not proof["requirements"]:
            _fail(proof["identity"], "proof has no requirement")
    suite_ids = []
    for suite in record["standalone_suites"]:
        _keys(suite, {"identity", "line", "methods", "requirements"}, "standalone record")
        path, _ = _identity(suite["identity"], "standalone record")
        required_paths.add(path)
        suite_ids.append(suite["identity"])
        if type(suite["line"]) is not int or suite["line"] < 1 or not isinstance(suite["methods"], list) or not suite["methods"]:
            _fail(suite["identity"], "invalid standalone definition")
        names = []
        for method in suite["methods"]:
            _keys(method, {"name", "line"}, suite["identity"])
            name = _text(method["name"], suite["identity"])
            if not name.isidentifier() or not name.startswith("test_") or type(method["line"]) is not int or method["line"] < 1:
                _fail(suite["identity"], "invalid standalone method")
            names.append(name)
        if len(names) != len(set(names)):
            _fail(suite["identity"], "duplicate standalone method")
        if not _references(suite["requirements"], record["requirements"], suite["identity"]):
            _fail(suite["identity"], "suite has no requirement")
    if len(identities) != len(set(identities)) or len(suite_ids) != len(set(suite_ids)) or set(identities) & set(suite_ids):
        _fail("inventory record", "duplicate identity")
    hashes = record["source_hashes"]
    if not isinstance(hashes, dict) or not required_paths <= set(hashes):
        _fail("inventory record", "missing source hash binding")
    for path, digest in hashes.items():
        _relative(path, "source_hashes")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            _fail(path, "invalid SHA-256")
    _keys(record["summary"], SUMMARY_KEYS, "inventory summary")
    if any(type(v) is not int or v < 0 for v in record["summary"].values()) or record["summary"] != _summary(record["registered"], record["standalone_suites"], record["requirements"]):
        _fail("inventory summary", "summary differs from proof records")


def render_inventory_block(inventory):
    _validate_record(inventory)
    return BEGIN + "\n" + json.dumps(inventory, ensure_ascii=False, sort_keys=True, indent=2) + "\n" + END


def read_matrix_inventory(markdown):
    starts, ends = [], []
    lines = markdown.splitlines()
    for index, line in enumerate(lines):
        if "PROOF INVENTORY" not in line:
            continue
        if line == BEGIN:
            starts.append(index)
        elif line == END:
            ends.append(index)
        else:
            _fail("matrix", "malformed or unsupported inventory marker")
    if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
        _fail("matrix", "missing, duplicate or crossed inventory record")
    record = _json("\n".join(lines[starts[0] + 1:ends[0]]), "matrix")
    _validate_record(record)
    return record


def compare_matrix_inventory(record, live):
    _validate_record(record)
    _validate_record(live)
    return [f"proof inventory differs: {key}" for key in live if record[key] != live[key]]
