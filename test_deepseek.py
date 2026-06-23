import requests

API_KEY = "sk-df07db4db82f4045ab245d78cf884cb8"

response = requests.post(
    "https://api.deepseek.com/chat/completions",
    headers={
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    },
    json={
        "model": "deepseek-chat",
        "messages": [
            {
                "role": "user",
                "content": "Halo"
            }
        ]
    }
)

print(response.status_code)
print(response.text)