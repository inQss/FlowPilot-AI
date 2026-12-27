def suggest_actions(task: dict) -> list[str]:
    """Return suggestions only; never perform external side effects."""
    actions = ["review_task"]
    if task.get("priority") == "high": actions.append("flag_for_attention")
    if task.get("category") == "customer_support": actions.append("customer_response_needed")
    return actions
