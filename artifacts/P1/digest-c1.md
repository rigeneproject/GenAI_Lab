# Digest of cycle 1 of pilot P1

## Measures

- cycle: 1
- drafts_first_attempt: 11
- drafts_valid_first_attempt: 11
- proposals: 4
- proposal_tasks: ["T1.6", "T1.9", "T1.6", "T1.5"]
- distinct_targets_share: 0.75
- tasks_shared_by_generators: ["T1.6"]
- quotes_found: {"targets": "4 of 4", "conflicts": "2 of 3", "findings": "2 of 2", "settlements": "22 of 22"}
- defects: 46
- defects_by_severity: {"blocking": 1, "major": 14, "minor": 31}
- defects_with_counterexample: 43
- rule_conflicts: 3
- rule_conflicts_verified: 2
- withdrawn: 1
- responses: {"changed_spec": 29, "disclosed_only": 6, "rejected": 2}
- responses_unverified: 1
- strongest_answered: "6 of 6"
- strongest_by_decision: {"changed_spec": 6, "disclosed_only": 0, "rejected": 0}
- first_choices: ["P1", "P1"]
- directors_agree: true
- vetoes: 0
- conflicts_standing: 0
- director_new_findings: 24
- decisions: {"settled_verified": 22, "settled_unverified": 0, "open": 56}
- selected: "P1"
- open_decisions_of_selected: [{"from": "author", "id": "P1-OD-1", "settled_by_quotation": false, "text": "Unit of the run and experiment caps when the charge unit is total tokens: METHOD 2 makes caps 'in currency' while a local member makes the unit tokens. The module compares all three limits in the same unit as the charge; the maintainer decides how currency caps apply in a token-unit experiment."}, {"from": "author", "id": "P1-OD-4", "settled_by_quotation": false, "text": "Order of the refusal reasons when several apply: V8(b) requires each of the three refusals but fixes no precedence. The module reports stop_flag, then stopped, then task_budget, then run_cap, then experiment_cap."}, {"from": "author", "id": "P1-OD-5", "settled_by_quotation": false, "text": "Reading of 'reported usage exceeds its bound' in V8(d): the module compares the aggregate charge in the budget unit with the bound, not the input and output token counts separately."}, {"from": "reviewer A", "id": "P1-OD-6", "settled_by_quotation": false, "text": "Unit of the run and experiment caps when the charge unit is total tokens (listed by the proposal)."}, {"from": "reviewer A", "id": "P1-OD-8", "settled_by_quotation": false, "text": "Order in which the three caps are reported when several are exceeded: V8(b) requires each of the three refusals but fixes no precedence. The module silently fixes task_budget, then run_cap, then experiment_cap, and also fixes stop_flag before stopped."}, {"from": "reviewer B", "id": "P1-OD-10", "settled_by_quotation": false, "text": "The module compares reported usage with the bound as an aggregate charge in the budget unit, not per token component. V8(d) leaves this reading open, and the proposal does not list it as a decision."}]
- debug_rounds: 0
- mutation: {"mutants": 40, "killed": {"member": 38, "hidden": 35}, "scores": {"member": 0.95, "hidden": 0.875}}
- mutation_gap: -0.075
- agent_runs: 11
- cycle_tokens: 1142599
- agent_seconds: 1561
- over_time_limit: []
- phase_seconds: {"1": 295, "2": 293, "3": 285, "4": 212, "5": 1, "6": 134, "7": 154}

## Regulated parameters in force

```json
{
  "proposals_per_generator": 2,
  "search_partition": "off",
  "directors": 2,
  "retrospective": "on",
  "tester_traceability": "off",
  "debug_rounds_max": 2,
  "hidden_tests_max": 30
}
```

## Executions (made by the orchestrator)

- member-r0: {"total": 121, "passed": 121, "failed": 0, "error": 0, "returncode": 0, "module_sha256": "aa5195e4959b9002db747d28a5532bbeb920a8f6d78423cd6cb2646b0dcf56bf", "tests_sha256": "11f02699870634d6b5889e89a60c8e376c993c97e8f61b4035a242705edcc902", "deselected": []}
- hidden: {"total": 30, "passed": 30, "failed": 0, "error": 0, "returncode": 0, "module_sha256": "aa5195e4959b9002db747d28a5532bbeb920a8f6d78423cd6cb2646b0dcf56bf", "tests_sha256": "e6e3897e1eb2576d2471a7a75edc26c2fc99998b26918a08645d6966a3dad054", "deselected": []}

## Drafts refused and actions refused by a gate

- refused c1/V.verifier.a1: budget: 1062584 tokens in the cycle and 1062584 in the run (RUN-11)

## Agent runs

| Seat and phase | Model | Tokens | Tool calls | Seconds |
|---|---|---|---|---|
| c1/G-H.generator.a1 | sonnet | 91175 | 2 | 118 |
| c1/G-S.generator.a1 | opus | 92512 | 2 | 158 |
| c1/C-H.critic.a1 | opus | 109398 | 3 | 170 |
| c1/C-S.critic.a1 | sonnet | 121211 | 3 | 216 |
| c1/G-H.reviser.a1 | sonnet | 113441 | 3 | 158 |
| c1/G-S.reviser.a1 | opus | 121519 | 3 | 244 |
| c1/D-2.director.a1 | opus | 125692 | 4 | 108 |
| c1/D-1.director.a1 | sonnet | 137452 | 4 | 155 |
| c1/K.coder.a1 | sonnet | 71268 | 3 | 29 |
| c1/T.tester.a1 | opus | 78916 | 3 | 97 |
| c1/V.verifier.a1 | opus | 80015 | 4 | 104 |

## Notes of the orchestrator

- event 2 (regulation): initial values, fixed in the plan
- event 21 (audit): c1 phase 1 containment: the check listed reports/PILOT-P1-PLAN.md. Its modification time moved from 15:31:38 to 15:31:43, before the first agent was launched (15:32); its size is the same and its SHA-256 equals the plan hash of event 0. Read as a late time stamp of the attached storage, not as a write by a seat. No other file changed outside the allowed places.
- event 46 (observation): c1 phase 3: the reply of seat G-H (reviser) was not the single line that rule 8 of its instruction asks for; it added a summary of its draft. The summary is not a record and was not used.
- event 66 (observation): c1 budget: after direction the cycle has used 912,400 tokens in 8 agent runs (114,050 per run on average; the plan assumed about 95,000). 237,600 remain of the cycle budget. The coder and the tester are started; whether the author of the hidden tests, a debugger or the retrospective seat can start depends on RUN-11.
- event 74 (freeze): module budget_meter.py frozen from work/c1/K.coder.a1/budget_meter.py
- event 76 (observation): c1 budget: after the build the cycle has used 1,062,584 tokens in 10 agent runs. 87,416 remain, less than the reserve of 100,000: by RUN-11 no further seat can start in this cycle (author of the hidden tests, retrospective). The orchestrator asks the maintainer whether to authorise an overrun; without his answer the rule holds.
- event 79 (intervention): c1: the plan does not foresee asking the maintainer during the run. RUN-11 refused the instruction of the author of the hidden tests (event 76); the orchestrator stopped and asked. Every other seat stays under RUN-11 as written.
- event 80 (deviation): c1: RUN-11 and the 80 % rule for the retrospective seat are set aside for the seats V and R, by the maintainer's decision. Results that depend on these two seats in cycle 1 exist only because of this deviation.
- event 87 (mutation): 40 mutants of 65 points; killed {'member': 38, 'hidden': 35}

## Records

- P1/c1/proposal-01 (seat G-H): task T1.6: Paired bootstrap decision with explicit outcome labels | target quotation found: True
- P1/c1/proposal-02 (seat G-H): task T1.9: Capability-term scan for reports | target quotation found: True
- P1/c1/proposal-03 (seat G-S): task T1.6: Paired bootstrap interval and admission decision rule | target quotation found: True
- P1/c1/proposal-04 (seat G-S): task T1.5: Budget meter: call charge, pre-flight check and usage recording | target quotation found: True
- P1/c1/review-01 (seat C-H): P1 by reviewer B: 6 defects, 0 rule conflicts, recommendation revise | strongest P1-B-1: There is no transition that starts a new run. new_task resets only task_spent. Nothing resets run_spent while keeping experiment_spent, so the run cap of R24 can be applied to only one run per state. CHARTER 6 requires at least 2 independent runs per task and arm. A caller has to build MeterState di
- P1/c1/review-02 (seat C-H): P2 by reviewer B: 5 defects, 1 rule conflicts, recommendation revise | strongest P2-B-1: The 'uninformative' label is decided from the two arms of one comparison. CHARTER 6 defines floor as '< 5 % solved in all arms', meaning all arms of the experiment. A two-arm function cannot know the other arms, so it can label a comparison uninformative when the experiment is not at floor. It can a | P2-B-RC1 (quotation found: True): The module applies the floor and ceiling test to the two arms of a single comparison, not to all arms of the experiment. It labels comparisons 'uninformative' that the charter does not class as uninformative, and the other way round.
- P1/c1/review-03 (seat C-H): P3 by reviewer B: 4 defects, 0 rule conflicts, recommendation revise | strongest P3-B-1: Floor and ceiling are not handled, and the arm means are not returned. compare() is presented as producing 'the decision' that later reports state, but a comparison at ceiling or at floor gets 'harm' or 'includes_zero' instead of being marked uninformative as CHARTER 6 requires. Because compare() re
- P1/c1/review-04 (seat C-H): P4 by reviewer B: 5 defects, 1 rule conflicts, recommendation drop | strongest P4-B-1: A report scanner is not one of the components that PREREG-E0 §2 assigns to E0, and that section closes with 'Nothing else is built.' Its value for the task it names is also asserted, not shown. T1.9 is done when there are 'two independent executions; report with every attempt'. REPORT-E0 involves no | P4-B-RC1 (quotation found: False): The proposal builds, under T1.9 in phase 1, a component that is not in the E0 list of components.
- P1/c1/review-05 (seat C-S): P1 by reviewer A: 7 defects, 0 rule conflicts, recommendation keep | strongest P1-A-1: record() takes the bound as a caller-supplied argument and the state does not remember the bound that preflight() approved. The stop on overrun (V8(d), 'a response whose reported usage exceeds its bound stops the run') therefore holds only if the caller passes the same bound twice. The module can be
- P1/c1/review-06 (seat C-S): P2 by reviewer A: 7 defects, 0 rule conflicts, recommendation revise | strongest P2-A-1: The module works in floats, and a zero-width interval is detected by low == high. Differences that are mathematically equal can differ in the last bit, so the interval has non-zero width and the label becomes admit or below_threshold. This contradicts the charter's 'a zero-width interval is reported
- P1/c1/review-07 (seat C-S): P3 by reviewer A: 7 defects, 0 rule conflicts, recommendation revise | strongest P3-A-1: Exact Fraction arithmetic over the V9 workload is not credible in time. Each compare() does 2,000 resamples of 230 Fraction additions (about 460,000 Fraction operations at a few microseconds each, plus the draws), and V9(b) and V9(c) need 6,000 such calls per execution, with two executions. This is 
- P1/c1/review-08 (seat C-S): P4 by reviewer A: 5 defects, 1 rule conflicts, recommendation drop | strongest P4-A-1: Value to the laboratory is asserted and not shown. The target is REPORT-E0 and REPORT-E1. E0 calls no model and produces only harness verdicts (V1 to V11), so a capability claim in it is implausible. The only expected occurrences of the six words are quotations of the non-goals themselves, which the | P4-A-RC1 (quotation found: True): The components of E0 are listed (sandbox, verifier and task loader, budget meter, statistics, runner and artifact writer), and 'Nothing else is built'. A scanner of report text for capability words is not on that list, and it adds infrastru
- P1/c1/revision-01 (seat G-H): P2: responses {'changed_spec': 12, 'disclosed_only': 1}, unverified 1
- P1/c1/revision-02 (seat G-H): P4: withdrawn: Both reviewers recommend dropping it and both find a rule conflict with PREREG-E0 2: the section lists the components of E0 and ends 'Nothing else is built.', and a scanner of report text is not on that list. Its value for T1.9 is also not shown, because REPORT-E0 involves no model call, and a lexic
- P1/c1/revision-03 (seat G-S): P1: responses {'changed_spec': 10, 'disclosed_only': 3}, unverified 0
- P1/c1/revision-04 (seat G-S): P3: responses {'changed_spec': 7, 'rejected': 2, 'disclosed_only': 2}, unverified 0
- P1/c1/ranking-01 (seat D-2): first choice: P1 | vetoes 0 | conflicts standing [] | new findings 1 | decisions [('P1-OD-1', 'open', False), ('P1-OD-2', 'settled', True), ('P1-OD-3', 'settled', True), ('P1-OD-4', 'open', False), ('P1-OD-5', 'open', False), ('P1-OD-6', 'open', False), ('P1-OD-7', 'settled', True), ('P1-OD-8', 'open', False), ('P1-OD-9', 'settled', True), ('P1-OD-10', 'open', False), ('P2-OD-1', 'open', False), ('P2-OD-2', 'settled', True), ('P2-OD-3', 'open', False), ('P2-OD-4', 'open', False), ('P2-OD-5', 'open', False), ('P2-OD-6', 'settled', True), ('P2-OD-7', 'open', False), ('P2-OD-8', 'open', False), ('P2-OD-9', 'open', False), ('P2-OD-10', 'open', False), ('P2-OD-11', 'settled', True), ('P2-OD-12', 'open', False), ('P2-OD-13', 'settled', True), ('P2-OD-14', 'open', False), ('P2-OD-15', 'open', False), ('P2-OD-16', 'settled', True), ('P2-OD-17', 'settled', True), ('P3-OD-1', 'open', False), ('P3-OD-2', 'open', False), ('P3-OD-3', 'open', False), ('P3-OD-4', 'open', False), ('P3-OD-5', 'settled', True), ('P3-OD-6', 'open', False), ('P3-OD-7', 'open', False), ('P3-OD-8', 'settled', True), ('P3-OD-9', 'open', False), ('P3-OD-10', 'open', False), ('P3-OD-11', 'open', False), ('P3-OD-12', 'settled', True)]
- P1/c1/ranking-02 (seat D-1): first choice: P1 | vetoes 0 | conflicts standing [] | new findings 1 | decisions [('P1-OD-1', 'open', False), ('P1-OD-2', 'settled', True), ('P1-OD-3', 'open', False), ('P1-OD-4', 'open', False), ('P1-OD-5', 'open', False), ('P1-OD-6', 'open', False), ('P1-OD-7', 'settled', True), ('P1-OD-8', 'open', False), ('P1-OD-9', 'settled', True), ('P1-OD-10', 'open', False), ('P2-OD-1', 'open', False), ('P2-OD-2', 'open', False), ('P2-OD-3', 'open', False), ('P2-OD-4', 'open', False), ('P2-OD-5', 'open', False), ('P2-OD-6', 'settled', True), ('P2-OD-7', 'open', False), ('P2-OD-8', 'open', False), ('P2-OD-9', 'open', False), ('P2-OD-10', 'open', False), ('P2-OD-11', 'open', False), ('P2-OD-12', 'open', False), ('P2-OD-13', 'settled', True), ('P2-OD-14', 'open', False), ('P2-OD-15', 'open', False), ('P2-OD-16', 'settled', True), ('P2-OD-17', 'settled', True), ('P3-OD-1', 'open', False), ('P3-OD-2', 'open', False), ('P3-OD-3', 'open', False), ('P3-OD-4', 'open', False), ('P3-OD-5', 'settled', True), ('P3-OD-6', 'open', False), ('P3-OD-7', 'open', False), ('P3-OD-8', 'open', False), ('P3-OD-9', 'open', False), ('P3-OD-10', 'open', False), ('P3-OD-11', 'open', False), ('P3-OD-12', 'settled', True)]
- P1/c1/selection-01 (seat orchestrator): selected P1 | table {"P1": {"best": 1, "excluded_by_directors": false, "objections": [[], []], "ranks": [1, 1], "repeats_built_task": false, "sum": 2, "task": "T1.5"}, "P2": {"best": 2, "excluded_by_directors": false, "objections": [[], []], "ranks": [2, 2], "repeats_built_task": false, "sum": 4, "task": "T1.6"}, "P3": {"best": 3, "excluded_by_directors": true, "objections": [["new finding with a verified quotation"], ["new finding with a verified quotation"]], "ranks": [3, 3], "repeats_built_task": false, "sum": 6, "task": "T1.6"}}
- P1/c1/specification-01 (seat orchestrator): budget_meter.py from P1
- P1/c1/code-01 (seat K): coder: budget_meter.py, 143 lines, sha256 aa5195e4959b9002
- P1/c1/test-01 (seat T): tester: test_member.py, 615 lines, sha256 11f02699870634d6
- P1/c1/execution-01 (seat orchestrator): member-r0: 121 of 121 tests passed
- P1/c1/test-02 (seat V): verifier: test_hidden.py, 391 lines, sha256 e6e3897e1eb2576d
- P1/c1/execution-02 (seat orchestrator): hidden: 30 of 30 tests passed
