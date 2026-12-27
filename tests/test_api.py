def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200 and response.json()["status"] == "ok"

def test_analyze_and_approve(client):
    response = client.post("/api/analyze", json={"text":"Please prepare a quote for the customer."})
    assert response.status_code == 200
    task = response.json()["tasks"][0]
    assert task["status"] == "pending"
    approved = client.post(f"/api/tasks/{task['id']}/approve")
    assert approved.status_code == 200 and approved.json()["status"] == "approved"

def test_cannot_approve_twice(client):
    result = client.post("/api/analyze", json={"text":"Prepare the report."}).json()
    task_id = result["tasks"][0]["id"]
    client.post(f"/api/tasks/{task_id}/approve")
    assert client.post(f"/api/tasks/{task_id}/approve").status_code == 409
