# Branch evaluation protocol v1

This track asks whether a model can plan with incomplete assistance, beyond PRISM's five original candidate generators. Development uses kits (maximize the smaller coordinate, additive upgrades). All transfer layouts are sampled after freezing this protocol, simulator, evaluator, prompts and model pins. Use the first 15 hex digits of the freeze commit as a base-16 integer nonce. Neither seeds nor templates are model inputs. Template rules are designed here, not externally authored or blind. The independent holdout unit is a new simulated episode, not a new real-world domain.

## Sample and estimand

Draw the first 12 qualifying mural episodes (product, resource trade-offs) and 12 console episodes (absolute error, trade-offs and start-dependent lockouts) in sequence. Accept only distinct offer triples with a unique robust start whose two possible shocks require disjoint optimal responses. Exclude obsolete pairs matching an offer. No filtering by policy performance. The conditional sample deliberately tests contingent planning. Each episode has one sampled shock shared across policies. Seeds are held out from development. Once published this becomes a regression set.

## Before observing results

- Compare Qwen2.5 Instruct 1.5B and 7B Q4_K_M locally. Within each size run direct and partial PRISM on the same trials. Use pinned weights, greedy decoding, seed 42, a single-letter grammar over legal actions and up to three tokens per call. No rationale, retries, examples or prompts from other trajectories. Inference failures stop the run. Never drop cases.
- The model sees the current task, observations and legal letters. The assisted arm appends only reconciled start-plus-shock pairs calculated using the shared engine. No future outcome, utility, best action, final state or oracle is supplied. Later prompts may differ because actions change the available evidence and controls.
- Score planning by the best worst-case result obtainable with optimal recourse. Score completion by the best available move after the chosen start and realized shock, accepting all ties. Primary success requires both. Report exact paired counts for the primary metric. Completion alone is conditional on the policy's own choices. It does not prove a valid policy for the unobserved shock.
- Compare against exact uniform legal play and the same engine running a generic symbolic one-step policy. The latter optimizes immediate worst-case utility, then maximizes actual terminal utility. Ties break alphabetically. Also show full-information symbolic planning from visible rules as a separate control. The exhaustive evaluator is never a policy input.
- Report aid minus direct within size, larger minus smaller within treatment, symbolic vs uniform, and combined vs symbolic. These are system contrasts, not causal estimates of a latent reasoning mechanism. A larger checkpoint need not score higher. Do not pool this sample with the historical benchmark.
