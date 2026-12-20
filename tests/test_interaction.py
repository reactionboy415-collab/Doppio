import pytest
from doppio.turns import TurnGoal

def test_wizard_progression_same_labels():
    """Requirement: A genuinely new step can proceed after fresh target, scope and authorization checks."""
    goal = TurnGoal()
    
    # Page 1: "Next" button
    assert goal.distinguish_step({"label": "Next"}, {"page": "1"}) is True
    
    # Page 2: "Next" button (same label, new scope)
    assert goal.distinguish_step({"label": "Next"}, {"page": "2"}) is True
    
    # Redundant Page 2: "Next" button
    assert goal.distinguish_step({"label": "Next"}, {"page": "2"}) is False

def test_rebuilt_controls_normalization():
    """Requirement: Do not infer progress from a repaint or a changed control ID alone."""
    goal = TurnGoal()
    
    target_v1 = {"label": "Save", "id": "btn-1"}
    scope_v1 = {"role": "dialog", "id": "dlg-1"}
    
    assert goal.distinguish_step(target_v1, scope_v1) is True
    
    # Rebuilt UI: ID changes but semantics remain. Should be blocked.
    target_v2 = {"label": "Save", "id": "btn-2"}
    scope_v2 = {"role": "dialog", "id": "dlg-2"}
    assert goal.distinguish_step(target_v2, scope_v2) is False

def test_validation_feedback_handling():
    """Requirement: A validation error reaches a useful clarification without another activation."""
    goal = TurnGoal()
    
    target = {"label": "Submit"}
    scope = {"form": "login"}
    
    # 1. Action taken
    assert goal.distinguish_step(target, scope) is True
    
    # 2. Validation error appears (State changes to is_validation=True)
    assert goal.distinguish_step(target, scope, is_validation=True) is True
    
    # 3. Subsequent check with same validation state should stop (False)
    assert goal.distinguish_step(target, scope, is_validation=True) is False

def test_authorization_progression():
    """Requirement: Fresh authorization checks allow progression."""
    goal = TurnGoal()
    
    target = {"action": "delete"}
    scope = {"resource": "file"}
    
    # Attempt 1: Standard user auth
    assert goal.distinguish_step(target, scope, authorization={"role": "user"}) is True
    
    # Attempt 2: Elevated auth (different step)
    assert goal.distinguish_step(target, scope, authorization={"role": "admin"}) is True

def test_dialog_replay_matrix():
    """Deterministic check for the reported miss cases."""
    # Case: Native dialog - Review page stop
    goal = TurnGoal()
    assert goal.distinguish_step({"label": "Apply"}, {"name": "Review"}) is True
    assert goal.distinguish_step({"label": "Apply"}, {"name": "Review"}) is False
    
    # Case: Browser wizard - Multi-stage
    goal = TurnGoal()
    assert goal.distinguish_step({"label": "Next"}, {"stage": "1"}) is True
    assert goal.distinguish_step({"label": "Next"}, {"stage": "2"}) is True
    assert goal.distinguish_step({"label": "Next"}, {"stage": "2"}) is False
