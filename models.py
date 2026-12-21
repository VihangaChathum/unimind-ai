import json
from http.client import HTTPConnection

HELP = "Start Ollama locally (ollama serve), pull the selected local model and retry. Search Only remains available."


class Ollama:
    def __init__(self, name):
        self.name = name.strip()

    def ask(self, system, payload):
        conn = HTTPConnection("127.0.0.1", 11434, timeout=120)
        try:
            if not self.name or "cloud" in self.name.lower():
                raise ValueError()
            body = {
                "model": self.name,
                "stream": False,
                "format": "json",
                "system": system,
                "prompt": json.dumps(payload),
                "options": {"temperature": 0},
            }
            conn.request(
                "POST",
                "/api/generate",
                json.dumps(body),
                {"Content-Type": "application/json"},
            )
            response = conn.getresponse()
            if response.status != 200:
                raise ValueError()
            return json.loads(json.loads(response.read())["response"])
        except Exception as exc:
            raise RuntimeError(HELP) from exc
        finally:
            conn.close()


class FakeModel:
    """Test stub only. No generated answers."""

    def __init__(self, *responses):
        self.responses = iter(responses)
        self.calls = []

    def ask(self, system, payload):
        self.calls.append((system, payload))
        return next(self.responses)
