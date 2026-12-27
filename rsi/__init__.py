"""agent-rsi: a small harness that lets an agent improve itself from its own rollouts.
Right rollouts change the algorithm (only through a registry and a paired judge). Wrong rollouts change the model and the
harness (postmortem -> memory rule or code guard -> distillation samples)."""
__version__ = "0.2.0"
