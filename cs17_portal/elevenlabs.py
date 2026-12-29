import time

import requests

API_URL = "https://api.elevenlabs.io/v1"
TIMEOUT_SECONDS = 30
# Making a whole story takes longer than one sentence.
STORY_TIMEOUT_SECONDS = 120
# A small plan answers only a few requests at once, and a whole class does its homework at the same time.
BUSY = 429
BUSY_TRIES = 4
SECONDS_BETWEEN_TRIES = 1.5


class ElevenLabs:
	def __init__(self, api_key: str):
		self.api_key = api_key

	def save_agent(self, agent_id: str | None, config: dict) -> str:
		if agent_id:
			return self.request("PATCH", f"convai/agents/{agent_id}", json=config)["agent_id"]
		return self.request("POST", "convai/agents/create", json=config)["agent_id"]

	def save_secret(self, secret_id: str | None, name: str, value: str) -> str:
		if secret_id:
			body = {"type": "update", "name": name, "value": value}
			return self.request("PATCH", f"convai/secrets/{secret_id}", json=body)["secret_id"]
		return self.request("POST", "convai/secrets", json={"type": "new", "name": name, "value": value})[
			"secret_id"
		]

	def delete_secret(self, secret_id: str) -> None:
		self.send("DELETE", f"convai/secrets/{secret_id}")

	def start_conversation(self, agent_id: str, user_id: str) -> dict:
		return self.request(
			"POST",
			"convai/conversation/token",
			params={"agent_id": agent_id},
			json={"external_user_id": user_id},
		)

	def get_conversation(self, conversation_id: str) -> dict:
		return self.request("GET", f"convai/conversations/{conversation_id}")

	def get_recording(self, conversation_id: str) -> bytes:
		return self.send("GET", f"convai/conversations/{conversation_id}/audio").content

	def speak(self, text: str, voice_id: str, model: str, speed: float) -> bytes:
		body = {"text": text, "model_id": model, "voice_settings": {"speed": speed}}
		return self.send("POST", f"text-to-speech/{voice_id}", json=body).content

	def speak_together(self, lines: list[dict]) -> bytes:
		"""One recording in which each line has a voice of its own and can carry a tone, such as [worried]."""
		body = {"model_id": "eleven_v4", "inputs": lines}
		return self.send("POST", "text-to-dialogue", json=body, timeout=STORY_TIMEOUT_SECONDS).content

	def write_down(self, audio: bytes, file_name: str) -> str:
		response = self.send(
			"POST",
			"speech-to-text",
			# Without this, a cough or a silence comes back as words, such as "[laughs]".
			data={"model_id": "scribe_v3", "language_code": "en", "tag_audio_events": "false"},
			files={"file": (file_name, audio)},
		)
		return response.json()["text"]

	def request(self, method: str, path: str, **kwargs) -> dict:
		return self.send(method, path, **kwargs).json()

	def send(self, method: str, path: str, timeout: int = TIMEOUT_SECONDS, **kwargs) -> requests.Response:
		for tries_left in reversed(range(BUSY_TRIES)):
			response = requests.request(
				method,
				f"{API_URL}/{path}",
				headers={"xi-api-key": self.api_key},
				timeout=timeout,
				**kwargs,
			)
			if response.status_code != BUSY or not tries_left:
				break
			time.sleep(SECONDS_BETWEEN_TRIES)
		if not response.ok:
			raise requests.HTTPError(f"{response.status_code}: {response.text[:500]}", response=response)
		return response
