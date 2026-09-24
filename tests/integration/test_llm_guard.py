# ==============================================================================
# RSS v0.1.0 Kernel/Crucible Integration Proofs
# Module: Adapter Guard Integration
# Copyright (c) 2025-2026 Christain Robert Rose
#
# DUAL-LICENSE NOTICE:
# This software is released under a Dual-License model.
#
# 1. GNU Affero General Public License v3.0 (AGPLv3)
#    You may use, distribute, and modify this code under the terms of the AGPLv3.
#    If you convey this software, or a work based on it, the combined work must
#    be licensed as a whole under the AGPLv3 with source made available.
#    Network use counts: if you run a modified version on a server and let users
#    interact with it remotely, you must offer those users the complete
#    corresponding source under the AGPLv3.
#
# 2. Commercial / Contractor License Exception
#    If you wish to use this software in a closed-source, proprietary, or
#    commercial environment (including SaaS or network-accessible deployments)
#    without adhering to the AGPLv3 open-source requirements, you must obtain
#    a separate Contractor License from the author.
#
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
#
# This notice is a summary; the binding terms are LICENSE/AGPLv3.md and,
# where executed, a signed commercial agreement.
# ==============================================================================
"""Registered adapter/guard integration proof.

Direct: python -B tests/integration/test_llm_guard.py
"""
import io
import sys
import urllib.request
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for source_path in (ROOT / "tests", ROOT / "src"):
    if str(source_path) not in sys.path:
        sys.path.insert(0, str(source_path))

import proof_support as proof
from rss.core.config import RSSConfig
from rss.llm.adapter import LLMAdapter


def test_llm_fallback_cannot_hide_guard_violation():
    # REQUIREMENT: DOCS-04::adapter-guard-verdict
    proof.section("Adapter / guard / runner integration")
    config = RSSConfig(
        ollama_url="http://adapter.invalid:11434", ollama_model="fixture-model",
        temperature=0.125, max_tokens=37, llm_timeout=19,
        llm_availability_check_timeout=3,
    )
    pav = "The project deadline is Friday."
    question = "What is the project deadline?"
    terms = "deadline: the agreed completion date"
    offline = (
        f"{pav} Used 1 governed entry. Offline fallback engaged; "
        "response derived only from governed data."
    )

    # A caught transport exception must not fool the runner into a green result.
    # This nested guard intercepts before any connection, including proxy use.
    original_open = urllib.request.OpenerDirector.open
    with proof.deny_live_http() as attempts:
        proof.check(LLMAdapter(config).call(pav, terms, question) == offline,
              "HTTP guard refusal may be swallowed by adapter fallback")
    proof.check(attempts == [config.ollama_url + "/api/tags"],
          "HTTP guard records the swallowed attempt for the runner's failure verdict")
    proof.check(urllib.request.OpenerDirector.open is original_open,
          "HTTP guard restores the enclosing transport after use")

    # Exercise the actual acceptance verdict, isolated from this proof's counters.
    captured = io.StringIO()
    exit_code = None
    counters_before = (proof._pass, proof._fail, proof._errors, proof._funcs)
    with proof.isolated_counters():
        with redirect_stdout(captured):
            try:
                proof.run_tests("Guard rejection probe", [
                    lambda: LLMAdapter(config).call(pav, terms, question),
                ], forbid_http=True)
            except SystemExit as error:
                exit_code = error.code
    counters_after = (proof._pass, proof._fail, proof._errors, proof._funcs)
    proof.check(exit_code == 1 and "live HTTP guard blocked 1 unexpected request(s)" in captured.getvalue(),
          "acceptance exits nonzero after a swallowed live HTTP attempt")
    proof.check("0 assertions passed, 0 failed, 1 ERRORS" in captured.getvalue(),
          "HTTP guard failure is independent of ordinary assertion failures")
    # These checks belong to the outer proof, after nested state is restored.
    proof.check(counters_after == counters_before,
                "nested adapter probe restores enclosing counters")
    proof.check(urllib.request.OpenerDirector.open is original_open,
                "nested adapter probe restores enclosing transport")


if __name__ == "__main__":
    proof.run_tests("Adapter guard integration", [test_llm_fallback_cannot_hide_guard_violation],
                    forbid_http=True)
