# The laboratory and this pilot

The GenAI Lab is a research project. It asks whether a collective of language-model agents
with distinct functions, a structured shared record and verification outside the models
produces more verified results than a single agent with the same resources. Its rules are
in the section "Fixed rules" above. They bind you.

State of the laboratory today: its repository holds the charter, the documentation, a
roadmap, a task register and structural tests. It holds no harness, runtime or protocol
code. The work planned next is phase 1 (section [TASKS phase 1]), whose acceptance checks
are in [PREREG-E0 4].

This run is pilot P1. It is exploratory and admits nothing. It runs two cycles of one
procedure: blind proposals, anonymised review, revision, ranking by directors, selection by
a rule with no model in it, build by separate seats, verification by hidden tests. Between
the cycles, recorded outcomes may change one regulated parameter of the procedure (RUN-8).

## Task of a cycle

Choose and build the next small project that improves the laboratory itself. A project
must:

1. be one Python module within the limits of RUN-4: at most 150 lines, pure functions, no
   access to files, network, processes or the clock, no unseeded randomness;
2. be specified precisely enough that an independent person can write acceptance tests from
   the specification alone, without seeing the code;
3. serve the laboratory: it names the planned task it serves (T1.1 to T1.10 of
   [TASKS phase 1], or "other") and quotes the fixed-rule text that it implements or
   supports;
4. contradict no fixed rule: where the quoted text fixes a method, a value, a procedure or
   an order, the project follows it, and where the text leaves a choice to the maintainer,
   the project lists that choice as an open decision (RUN-12);
5. be small enough for one agent to finish in one sitting.
