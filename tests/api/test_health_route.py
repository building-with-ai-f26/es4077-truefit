"""Health check for the uptime checker (Build 5): answers fast, costs nothing, says nothing else."""

from app import rate_limit


def test_health_says_ok(client, fake_llm):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}
    assert r.headers["x-content-type-options"] == "nosniff"  # security headers still apply
    assert fake_llm.calls == [] and fake_llm.gap_calls == []  # never calls the model


def test_health_answers_head_requests(client):
    # Some uptime checkers ping with HEAD instead of GET.
    assert client.head("/health").status_code == 200


def test_health_is_not_rate_limited(client):
    # A checker pinging every few minutes must never use up a visitor's limits or be refused.
    assert "/health" not in rate_limit.AI_ROUTES | rate_limit.OTHER_ROUTES
    for _ in range(40):
        assert client.get("/health").status_code == 200
