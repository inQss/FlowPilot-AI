from app.services.analyzer import analyze_rules, classify, extract_due_date

def test_classifies_urgent_sales_request():
    assert classify("Urgent: prepare a quote for the customer") == ("sales", "high")

def test_extracts_iso_date():
    assert extract_due_date("Finish by 2030-05-12") == "2030-05-12"

def test_rules_provider_and_task():
    result = analyze_rules("Please send the invoice tomorrow.")
    assert result["provider"] == "rules"
    assert result["tasks"]
    assert result["tasks"][0]["due_date"] is not None
