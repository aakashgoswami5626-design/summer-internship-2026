from app import app, find_skills, credibility_check, make_skill_sprint


def test_skill_detection():
    skills = find_skills("I built a Python Flask app using SQL")
    assert "Python" in skills
    assert "Flask" in skills
    assert "SQL" in skills


def test_credibility_check():
    score, suggestions, actions, numbers, vague = credibility_check("Built an app that improved speed by 25%. Team player.")
    assert score > 0
    assert "built" in actions
    assert numbers


def test_skill_sprint():
    sprint = make_skill_sprint(["Python"])
    assert sprint["title"] == "7-Day Python Skill Gap Sprint"
    assert len(sprint["days"]) == 7


def test_health_route():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "ok"


def test_chat_route():
    client = app.test_client()
    response = client.post("/chat", json={"message": "How can I improve my resume?"})
    assert response.status_code == 200
    assert "resume" in response.json["reply"].lower()
