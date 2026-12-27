import re
from datetime import date, timedelta
URGENT = ("urgent", "asap", "immediately", "pilne", "natychmiast", "jak najszybciej")
HIGH = ("important", "high priority", "ważne", "wysoki priorytet")
LOW = ("when possible", "no rush", "kiedyś", "bez pośpiechu")
CATEGORY_KEYWORDS = {"sales": ("quote", "quotation", "estimate", "wycen", "ofert"), "customer_support": ("customer", "client", "complaint", "support", "klient", "reklamac", "zgłoszen"), "finance": ("invoice", "payment", "faktur", "płatno"), "operations": ("delivery", "shipment", "order", "dostaw", "zamów")}
def classify(text: str) -> tuple[str, str]:
    lowered = text.lower()
    priority = "high" if any(w in lowered for w in URGENT + HIGH) else "low" if any(w in lowered for w in LOW) else "medium"
    category = next((name for name, words in CATEGORY_KEYWORDS.items() if any(w in lowered for w in words)), "general")
    return category, priority
def extract_due_date(text: str) -> str | None:
    lowered, today = text.lower(), date.today()
    if "tomorrow" in lowered or "jutro" in lowered: return (today + timedelta(days=1)).isoformat()
    if "today" in lowered or "dzisiaj" in lowered or "dziś" in lowered: return today.isoformat()
    match = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", text)
    if match:
        try: return date.fromisoformat(match.group(1)).isoformat()
        except ValueError: return None
    return None
def split_candidates(text: str) -> list[str]:
    chunks = re.split(r"(?<=[.!?\n])\s+", text.strip())
    verbs = r"send|prepare|create|review|call|email|update|deliver|pay|check|finish|wyślij|przygotuj|zrób|sprawdź|skontaktuj|opłać|dostarcz|prześlij|napisz"
    return [c.strip(" \t\r\n-•") for c in chunks if len(c.strip()) >= 8 and re.search(rf"\b({verbs})\b", c, re.I)][:8]
def analyze_rules(text: str) -> dict:
    category, priority = classify(text)
    candidates = split_candidates(text) or [text.strip()[:240]]
    tasks = []
    for candidate in candidates:
        cat, prio = classify(candidate)
        tasks.append({"title": candidate[:240], "description": candidate, "category": cat if cat != "general" else category, "priority": "high" if any(w in candidate.lower() for w in ("urgent", "pilne")) else prio, "due_date": extract_due_date(candidate) or extract_due_date(text)})
    return {"summary": text.strip()[:500], "category": category, "priority": priority, "tasks": tasks, "provider": "rules"}
