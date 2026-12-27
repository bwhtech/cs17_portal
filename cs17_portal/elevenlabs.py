import requests

API_URL = "https://api.elevenlabs.io/v1"
TIMEOUT_SECONDS = 30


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

	def write_down(self, audio: bytes, file_name: str) -> str:
		response = self.send(
			"POST",
			"speech-to-text",
			data={"model_id": "scribe_v3", "language_code": "en"},
			files={"file": (file_name, audio)},
		)
		return response.json()["text"]

	def request(self, method: str, path: str, **kwargs) -> dict:
		return self.send(method, path, **kwargs).json()

	def send(self, method: str, path: str, **kwargs) -> requests.Response:
		response = requests.request(
			method,
			f"{API_URL}/{path}",
			headers={"xi-api-key": self.api_key},
			timeout=TIMEOUT_SECONDS,
			**kwargs,
		)
		if not response.ok:
			raise requests.HTTPError(f"{response.status_code}: {response.text[:500]}", response=response)
		return response
