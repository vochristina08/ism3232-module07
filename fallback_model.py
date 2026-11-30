# fallback_model.py
# Author: Christina Vo


class FallbackModel:
    """Use a backup model when the first model is unavailable."""

    def __init__(self, first, second):
        """Store the primary and backup models."""
        self.first = first
        self.second = second

    def decide(self, instructions, history, tools):
        """Ask the first model, then the second if needed."""
        decision = self.first.decide(instructions, history, tools)
        if decision is None:
            return self.second.decide(instructions, history, tools)
        return decision
