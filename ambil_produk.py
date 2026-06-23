import requests
import json

url = "https://makeup-api.herokuapp.com/api/v1/products.json?brand=maybelline"

data = requests.get(url).json()

with open("products.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("products.json berhasil dibuat")