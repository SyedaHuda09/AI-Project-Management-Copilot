from app.analytics import detect_risks

def test_detects_blocked_issue():
    sample={"issues":[{"key":"DEMO-1","summary":"Blocked task","status":"Blocked","blocked":True,"due_date":None}],"overdue":0,"blocked":1,"completion":0}
    risks=detect_risks(sample)
    assert any("blocked" in r["title"].lower() for r in risks)

def test_empty_project_has_no_risks():
    assert detect_risks({"issues":[],"overdue":0,"blocked":0,"completion":0}) == []
