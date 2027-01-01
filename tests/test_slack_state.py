import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from models.slack import SlackTrigger  # noqa: E402


class Response:
    status = 200


def test_trigger_keeps_state_between_notifications(monkeypatch):
    calls = []

    def fake_post(url, payload):
        calls.append(payload)
        return False, Response(), 200

    monkeypatch.setattr("models.slack.post_to_http_service", fake_post)
    trigger = SlackTrigger({
        "name": "Slack",
        "url": "https://example.invalid/webhook",
        "structure": {},
        "state": {"name": "Slack", "transitions": {
            "init": "assign",
            "assign": "close",
        }},
    })

    first = asyncio.run(trigger.trigger({"state": "next"}))
    second = asyncio.run(trigger.trigger({"state": "next"}))

    assert first == (200, "Slack channel triggered successfully")
    assert second == (400, "Invalid transition. State end")
    assert len(calls) == 1
