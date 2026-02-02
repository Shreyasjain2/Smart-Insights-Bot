from backend.llm.client import LLMClient

client = LLMClient()
response = client.generate("Say hello!")
print(response)