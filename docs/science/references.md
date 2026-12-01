# References

Sources behind the rules of the charter and the design of the experiments. Each entry says
what it is used for here. All were read on 2026-11-29; several are preprints and one is a
company engineering note, which is stated where it applies. Numbers quoted elsewhere in this
repository come from these sources and keep the scope the source gives them.

## Failure and limits of multi-agent systems

- **[Cemri2025]** M. Cemri et al., "Why Do Multi-Agent LLM Systems Fail?", arXiv:2503.13657
  (NeurIPS 2025). <https://arxiv.org/abs/2503.13657>
  Used for: failure rates of popular multi-agent frameworks and the three classes of failure
  (specification, inter-agent misalignment, task verification).
- **[Kim2025a]** Y. Kim et al., "Towards a Science of Scaling Agent Systems",
  arXiv:2512.08296; summary at
  <https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/>
  Used for: gains on parallelisable work, losses on sequential reasoning, error amplification
  with and without an orchestrator, diminishing returns when the single-agent baseline is
  already high.
- **[Zhang2025b]** H. Zhang et al., "Stop Overvaluing Multi-Agent Debate — We Must Rethink
  Evaluation and Embrace Model Heterogeneity", arXiv:2502.08788.
  <https://arxiv.org/abs/2502.08788>
  Used for: debate methods often failing to beat single-agent baselines; heterogeneity of
  models as the consistent improvement.
- **[Anthropic2025]** Anthropic, "How we built our multi-agent research system" (engineering
  note, 2025). <https://www.anthropic.com/engineering/multi-agent-research-system>
  Used for: the token cost of multi-agent systems relative to chat, and the share of
  performance differences that tracks tokens spent. Internal evaluation, not peer reviewed.

## Dependence between models

- **[Kim2025b]** E. Kim, A. Garg, K. Peng, N. Garg, "Correlated Errors in Large Language
  Models", ICML 2025, arXiv:2506.07962. <https://arxiv.org/abs/2506.07962>
  Used for: models agreeing on the same wrong answer far more often than chance, more so
  when they are accurate, also across providers.
- **[JudgeDep2026]** "Agreement Overstates Evidence: Error Dependence in LLM Judge
  Consensus", arXiv:2609.22512 (preprint, 2026). <https://arxiv.org/abs/2609.22512>
  Used for: the effective number of independent judges in a panel of frontier models, and
  the gain in independence from mixing frontier and open-weight models. The authors warn
  that the specific values rest on few residual errors and do not transfer to other panels.

## Ideas, execution and autonomous research

- **[Si2025]** C. Si, T. Hashimoto, D. Yang, "The Ideation–Execution Gap: Execution Outcomes
  of LLM-Generated versus Human Research Ideas", arXiv:2506.20803.
  <https://arxiv.org/abs/2506.20803>
  Used for: ideas rated higher before execution losing more after execution.
- **[Beel2025]** J. Beel, M.-Y. Kan, M. Baumgart, "Evaluating Sakana's AI Scientist",
  arXiv:2502.14297. <https://arxiv.org/abs/2502.14297>
  Used for: experiments failing on coding errors and established concepts labelled as novel
  in an independent evaluation of an autonomous research system.
- **[Mitchener2025]** L. Mitchener et al., "Kosmos: An AI Scientist for Autonomous
  Discovery", arXiv:2511.02824 (preprint). <https://arxiv.org/abs/2511.02824>
  Used for: a structured shared state as the means of coherence over long runs; statements
  traced to code or literature; the share of statements independent experts found supported.
- **[CoScientist2026]** Google DeepMind, "Co-Scientist: A multi-agent AI partner to
  accelerate research" (2026-05-19).
  <https://deepmind.google/blog/co-scientist-a-multi-agent-ai-partner-to-accelerate-research/>
  Earlier description: <https://research.google/blog/accelerating-scientific-breakthroughs-with-an-ai-co-scientist/>
  Used for: the generate, review, rank and evolve structure; validation in the laboratory;
  scientists reviewing the final proposal.
- **[Swanson2025]** K. Swanson et al., the Virtual Lab study, Nature (2025); press summary at
  <https://www.eurekalert.org/news-releases/1092265>
  Used for: a principal-investigator agent with specialist agents under human guidance, with
  experimental validation of the designs.
- **[Gao2026]** S. Gao, A. Fang, M. Zitnik, "AutoScientists: Self-Organizing Agent Teams for
  Long-Running Scientific Experimentation", arXiv:2605.28655 (preprint).
  <https://arxiv.org/abs/2605.28655>
  Used for: teams formed from a shared experimental state without a central orchestrator,
  evaluated on leaderboards at matched budgets.

## Self-improvement of the scaffold

- **[Zhang2025a]** J. Zhang, S. Hu, C. Lu, R. Lange, J. Clune, "Darwin Gödel Machine:
  Open-Ended Evolution of Self-Improving Agents", arXiv:2505.22954 (ICLR 2026).
  <https://arxiv.org/abs/2505.22954>
  Used for: self-modification of agent code with frozen models, validated on benchmarks;
  objective hacking, more frequent when the checking functions are visible to the agent.
- **[Karpathy2026]** A. Karpathy, autoresearch (open-source project, March 2026); described in
  <https://venturebeat.com/technology/andrej-karpathys-new-open-source-autoresearch-lets-you-run-hundreds-of-ai>
  Used for: the keep-or-undo loop driven by one measured metric and a fixed time budget.
- **[Zhuge2024]** M. Zhuge et al., "GPTSwarm: Language Agents as Optimizable Graphs", ICML
  2024, arXiv:2402.16823. <https://arxiv.org/abs/2402.16823>
  Used for: agents as graphs whose connections are optimised against a benchmark score, the
  precedent for outcome-weighted routing (E5).

## Roles, councils and benchmarks

- **[Basil2025]** S. Basil et al., "Playing Pretend: Expert Personas Don't Improve Factual
  Accuracy", arXiv:2512.05858. <https://arxiv.org/abs/2512.05858>
  Used for: role labels in prompts not improving accuracy.
- **[Karpathy2025]** A. Karpathy, llm-council (open-source project, 2025).
  <https://github.com/karpathy/llm-council>
  Used for: the smallest form of a heterogeneous panel: independent answers, anonymised
  mutual review, one synthesising model.
- **[Jain2024]** N. Jain et al., "LiveCodeBench: Holistic and Contamination Free Evaluation
  of Large Language Models for Code", ICLR 2025, arXiv:2403.07974.
  <https://arxiv.org/abs/2403.07974> · <https://github.com/LiveCodeBench/LiveCodeBench>
  Used for: programming tasks tagged with release dates, the candidate admission suite.

## A parallel laboratory

- **[GenAILabGPT2026]** GenAI Lab_GPT, a laboratory with the same purpose as this one, built
  for the maintainer by a builder of another provider (2026).
  <https://github.com/rigeneproject/GenAi_Lab_GPT>, commit `894740e`; read on 2026-11-30.
  Used for: the requirements on a member adapter; an open-weight member pinned by hash and
  served locally; a closed grammar for a rule that may change; and three observations of its
  exploratory pilots E01 to E03: unanimous votes for a candidate with no measured gain, fact
  sheets that a model could not fill faithfully, and constant policies as a term of
  comparison. One replica each and one small model in every seat: these are observations,
  not evidence for a hypothesis. Read and checked in
  [`REVIEW-GPT-LAB.md`](../../reports/REVIEW-GPT-LAB.md).
