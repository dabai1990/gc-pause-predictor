# Limitations

1. **Synthetic data only.** The generator approximates plausible GC-cycle summaries but does not represent a specific production collector.
2. **No runtime integration.** The prototype does not instrument a JVM, VM, or language runtime.
3. **Simplified pause model.** The pause-time equation is transparent and useful for experiments, but real pause behavior may involve scheduler effects, object graph topology, hardware caches, NUMA behavior, synchronization costs, and implementation-specific details.
4. **Single workload family.** The default generator creates one broad synthetic distribution rather than multiple independently modeled workloads.
5. **Batch learning.** The model is trained offline. It does not address online learning, drift detection, or low-overhead deployment.
6. **Limited causal interpretation.** Feature importance can suggest useful signals, but it does not prove that changing packet scheduling would reduce pauses in a real collector.

# Future work

- Evaluate the approach on public or newly collected GC traces.
- Add temporal features across consecutive cycles.
- Compare calibrated logistic regression, gradient boosting, and monotonic models.
- Model workload shifts explicitly.
- Add a small simulator for alternative packet-scheduling policies.
- Study whether predicted risk could trigger adaptive packet sizing or worker allocation in a controlled runtime experiment.
