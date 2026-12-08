import base64
import os
import requests

# 如果没有在系统环境变量中设置，可以在这里临时指定
# os.environ["GEMINI_API_KEY"] = "你的_API_KEY"

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise ValueError("请先设置 GEMINI_API_KEY 环境变量，或在脚本第 6 行填入你的 Key")

url = "https://generativelanguage.googleapis.com/v1beta/interactions"
headers = {
    "x-goog-api-key": api_key,
    "Content-Type": "application/json",
    "Api-Revision": "2026-05-20",
}
payload = {
    "model": "gemini-nano-banana-2.1",
    "input": [
        {
            "type": "text",
            "text": "Create a minimalist flat icon of a coffee cup on a white background",
        }
    ],
}

resp = requests.post(url, headers=headers, json=payload, timeout=60)
if resp.status_code != 200:
    print(f"请求失败 ({resp.status_code}): {resp.text}")
    raise SystemExit(1)

data = resp.json()
output_image = data.get("output_image") or {}
image_b64 = output_image.get("data")

if not image_b64:
    for item in data.get("outputs", []):
        if item.get("type") == "image" and item.get("data"):
            image_b64 = item["data"]
            break

if image_b64:
    with open("test_output.png", "wb") as f:
        f.write(base64.b64decode(image_b64))
    print("成功：图片已保存为 test_output.png")
else:
    print("未返回图片数据：", data)
