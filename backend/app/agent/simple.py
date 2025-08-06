from ollama import chat
from ollama import ChatResponse

response: ChatResponse = chat(
    model="gemma3n:e4b",
    messages=[
        {
            "role": "user",
            "content": "What is the weather in Boston?",
        },
    ],
)

print(response.message)
