"""Import compatibility for client integrations."""

import dataclasses
from typing import Any, List, Optional, Union

from .providers.detector import Detector

__all__ = ["Detector", "TurnGoal", "Step"]


@dataclasses.dataclass(frozen=True)
class Step:
    """Represents a discrete interaction step with normalized properties."""
    target_summary: Union[str, tuple]
    scope_summary: Union[str, tuple]
    auth_summary: Union[str, tuple]
    is_validation_state: bool = False


class TurnGoal:
    """
    Manages the progression of a multi-stage dialog or wizard.
    Prevents redundant activations while allowing genuine progression.
    """
    def __init__(self):
        self._history: List[Step] = []

    def distinguish_step(
        self, 
        target: Any, 
        scope: Any, 
        authorization: Any = None,
        is_validation: bool = False
    ) -> bool:
        """
        Determines if the current step is a genuinely new progression.
        
        Args:
            target: The primary control or element being interacted with.
            scope: The context or container of the interaction.
            authorization: Security or process authorization state.
            is_validation: Whether the current state is a validation feedback.
            
        Returns:
            True if the step is new and should proceed, False if it's a redundant repeat.
        """
        t_sum = self._summarize(target)
        s_sum = self._summarize(scope)
        a_sum = self._summarize(authorization)
        
        current_step = Step(
            target_summary=t_sum,
            scope_summary=s_sum,
            auth_summary=a_sum,
            is_validation_state=is_validation
        )

        # Handle validation state progression
        if is_validation:
            # If we've already registered this exact validation state, it's a repeat.
            if any(s.is_validation_state and 
                   s.target_summary == t_sum and 
                   s.scope_summary == s_sum for s in self._history):
                return False
            self._history.append(current_step)
            return True

        # Check for redundancy against all past steps.
        # If a previous step matches this activation (same target, scope, and auth), block it.
        for past_step in self._history:
            if (past_step.target_summary == t_sum and 
                past_step.scope_summary == s_sum and 
                past_step.auth_summary == a_sum):
                return False

        self._history.append(current_step)
        return True

    def _summarize(self, obj: Any) -> Union[str, tuple]:
        """
        Produces a stable, value-based representation of a control, scope, or auth object.
        Excludes volatile properties like memory addresses or internal IDs to handle rebuilt controls.
        """
        if obj is None:
            return ""
        
        # Handle dictionary-like objects (e.g., UI element descriptors)
        if hasattr(obj, 'items') or isinstance(obj, dict):
            data = obj if isinstance(obj, dict) else dict(obj.items())
            # Filter out known volatile keys that change on repaint/rebuild
            # but don't change the semantic nature of the control.
            stable = {
                str(k): str(v) for k, v in data.items() 
                if k not in ('id', 'handle', 'ptr', 'address', 'timestamp', 'index', 'hash')
            }
            return tuple(sorted(stable.items()))
        
        # Handle objects with internal state (e.g., DTOs)
        if hasattr(obj, '__dict__'):
            stable = {
                str(k): str(v) for k, v in obj.__dict__.items()
                if not k.startswith('_') and k not in ('id', 'handle', 'ptr', 'address', 'hash')
            }
            return tuple(sorted(stable.items()))

        return str(obj)
