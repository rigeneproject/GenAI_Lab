"""Checks on two other formulations of the same specification, for the review in M2.

The maintainer collected in docs/ four answers to the same requests: the builder's own
("Versione 1"), that of the builder of the parallel laboratory ("Versione 2", no code in the
file) and two more, each with a script that the text says was run for "sixty minutes" on a
sequence of multidisciplinary projects ("Versione 3" and "Versione 4"). This file takes the
two scripts out of the text as they are, runs them, and then runs them again with what they
are supposed to respond to taken away. It answers three questions that can be checked:

1. Does the script give the numbers that the text reports? (as_given)
2. Do the numbers depend on the problems submitted, or on the members doing anything?
3. Can the script's own verdict on the four systems come out negative?

The two scripts need numpy. Nothing here is part of the model of M2; nothing is admitted.

Usage: python other_formulations_check.py [--source <the text in docs/>] [--out <json>]
"""

from __future__ import annotations

import argparse
import contextlib
import dataclasses
import hashlib
import io
import json
import platform
import sys
import types
from pathlib import Path

DEFAULT_SOURCE = (
    Path(__file__).resolve().parent.parent.parent
    / "docs"
    / "Architettura matematica del GenAI Lab.txt"
)
# Numbers that "Versione 3" gives for minute 0 and minute 60 as the result of an "analytic
# integration", before any script exists (same text, section "Quadro Quantitativo").
ANNOUNCED_BEFORE_ANY_CODE = {
    "index_psi": [1.00, 3.42],
    "algebraic_connectivity": [0.42, 0.79],
    "new_operators": [0, 14],
    "margin_of_the_error_threshold": [1.15, 0.78],
    "economic_efficiency": [1.00, 1.89],
    "validation_index": [0.31, 0.74],
}
SYSTEMS = ("laboratory", "seat_network", "rule_module", "model_of_change")
# "index_psi" and "index_phi" are the two texts' own measures of what the laboratory has
# become. They are reported under neutral names (R18): what they measure is the question.


def cut(lines: list[str], first_after_quotes: str, last_contains: str, keep_last: bool) -> str:
    start = next(
        i
        for i, line in enumerate(lines)
        if line.strip() == '"""' and lines[i + 1].startswith(first_after_quotes)
    )
    stop = next(i for i in range(start, len(lines)) if last_contains in lines[i])
    return "\n".join(lines[start : stop + keep_last]).replace("​", "") + "\n"


def load(code: str, name: str) -> dict:
    module = types.ModuleType(name)
    sys.modules[name] = module  # dataclasses look their module up by name
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(code, name, "exec"), module.__dict__)  # noqa: S102 - the point of the check
    return module.__dict__


def third(code: str) -> dict:
    """ "Versione 3": a field, a weight matrix, a matrix of rule activations, three time scales."""
    import numpy

    space = load(code, "third_formulation")
    config_type = next(v for v in space.values() if isinstance(v, type) and "seed" in vars(v))
    lab_type = next(v for v in space.values() if isinstance(v, type) and "DOMAINS" in vars(v))

    def run(no_problem: bool = False, no_links: bool = False, **changes: float) -> dict:
        config = config_type()
        for field, value in changes.items():
            setattr(config, field, value)
        lab = lab_type(config)
        start = lab.state.lambda2_fiedler
        if no_problem:
            nothing = numpy.zeros(config.n_semantic_bins)
            lab._forcing_profile = lambda index: nothing
        if no_links:
            lab.state.w_mat[:] = 0.0
        spread = [0.0]
        step = lab._intermediate_step

        def watched(*arguments: object, **more: object) -> object:
            rows = lab.state.epigenome
            spread[0] = max(spread[0], float(numpy.max(rows.max(axis=0) - rows.min(axis=0))))
            return step(*arguments, **more)

        lab._intermediate_step = watched
        with contextlib.redirect_stdout(io.StringIO()):
            last = lab.run_60_min_cycle()[-1]
            verdicts = [text for text, _ in lab.evaluate_evolutionary_status().values()]
        return {
            "index_psi": last["psi_agi"],
            "algebraic_connectivity": [round(start, 4), last["lambda2_fiedler"]],
            "new_operators": last["n_operatori_inediti"],
            "scaling_exponent": last["scaling_alpha"],
            "margin_of_the_error_threshold": last["margine_eigen"],
            "economic_efficiency": last["efficienza_economica"],
            "validation_index": last["j_val"],
            "largest_difference_between_two_members_rule_activations": spread[0],
            "verdicts": dict(zip(SYSTEMS, verdicts, strict=True)),
        }

    return {
        "announced_before_any_code": ANNOUNCED_BEFORE_ANY_CODE,
        "as_given": run(),
        "no_problem_submitted": run(no_problem=True),
        "no_links_and_no_learning": run(no_links=True, eta_heb=0.0, ricci_weight=0.0),
        "learning_rate_zero": run(eta_heb=0.0),
        "learning_rate_times_ten": run(eta_heb=0.95),
        "reset_at_a_change_of_problem_off": run(kappa_reset=0.0),
        "rule_activation_dynamics_off": run(k_acet=0.0, k_meth=0.0),
    }


def fourth(code: str) -> dict:
    """ "Versione 4": twenty scalars in [0, 1], moved towards inputs chosen by the author."""
    space = load(code, "fourth_formulation")
    projects = space["definisci_sequenza_60min"]()
    idle = [
        dataclasses.replace(
            project,
            qualita_media_rapporti=0.0,
            intensita_interazione=0.0,
            novita_utile=0.0,
            rigore_scientifico=0.0,
            efficienza_comp=0.0,
            coerenza_inter=0.0,
            codice_inutile=1.0,
        )
        for project in projects
    ]
    inputs = [field.name for field in dataclasses.fields(projects[0])][4:]

    def session(sequence: list, rules_change: bool = True) -> dict:
        state = space["stato_iniziale"](t0=0)
        state.V_L, state.V_B = space["valuta_L"](state.L), space["valuta_B"](state.B)
        state.V_G, state.V_E = space["valuta_G"](state.G), space["valuta_E"](state.E)
        state.V_tot = space["valuta_totale"](state.V_L, state.V_B, state.V_G, state.V_E)
        state.fitness = space["fitness_multiobiettivo"](0.40, 0.50, 0.45, 0.40, 0.35)
        rules = start_rules = space["MetaStato"]()
        first = None
        gains = {}
        for project in sequence:
            before = state.B.phi_cog
            for _ in range(project.durata_passi):
                given = {name: getattr(project, name) for name in inputs}
                state, changed = space["step_meta"](state, rules, **given)
                rules = changed if rules_change else start_rules
                first = first or (state.V_tot, state.B.phi_cog)
            gains[project.id] = round(state.B.phi_cog - before, 4)
        return {
            "total_evaluation": [round(first[0], 4), round(state.V_tot, 4)],
            "index_phi": [round(first[1], 4), round(state.B.phi_cog, 4)],
            "evaluations": dict(
                zip(
                    SYSTEMS,
                    (round(v, 4) for v in (state.V_L, state.V_B, state.V_G, state.V_E)),
                    strict=True,
                )
            ),
            "gain_of_index_phi_per_project": gains,
        }

    return {
        "as_given": session(projects),
        "rules_of_change_frozen": session(projects, rules_change=False),
        "projects_in_reverse_order": session(list(reversed(projects))),
        "no_work_at_all": session(idle),
        "no_work_at_all_rules_frozen": session(idle, rules_change=False),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument(
        "--out", type=Path, default=Path(__file__).with_name("other_formulations_check.json")
    )
    arguments = parser.parse_args()
    try:
        import numpy
    except ImportError:
        print("numpy is not installed: the two scripts cannot run here")
        return 2
    text = arguments.source.read_bytes()
    lines = text.decode("utf-8").split("\n")
    codes = {
        "third": cut(
            lines, "Laboratorio-Cervello Matematico Autopoietico", 'print(f"- {subsys}', True
        ),
        "fourth": cut(
            lines,
            "FORMULAZIONE MATEMATICA COMPUTAZIONALE",
            "La sessione di 60 minuti è stata eseguita",
            False,
        ),
    }
    report = {
        "meta": {
            "run": "checks on two other formulations of the specification, for the review in M2",
            "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "source": arguments.source.name,
            "source_sha256": hashlib.sha256(text).hexdigest(),
            "extracted_sha256": {
                name: hashlib.sha256(code.encode("utf-8")).hexdigest()
                for name, code in codes.items()
            },
            "extracted_lines": {name: code.count("\n") for name, code in codes.items()},
            "python": platform.python_version(),
            "numpy": numpy.__version__,
        },
        "third_formulation": third(codes["third"]),
        "fourth_formulation": fourth(codes["fourth"]),
    }
    arguments.out.write_text(
        json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"written {arguments.out.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
