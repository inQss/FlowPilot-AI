from app.services.workflow import suggest_actions

def test_high_priority_suggests_attention():
    assert "flag_for_attention" in suggest_actions({"priority":"high","category":"general"})

def test_support_suggests_response():
    assert "customer_response_needed" in suggest_actions({"priority":"low","category":"customer_support"})
