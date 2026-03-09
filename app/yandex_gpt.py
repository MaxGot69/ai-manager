# app/yandex_gpt.py
import httpx
import json
import os
from dotenv import load_dotenv

load_dotenv()

class YandexGPTLite:
    def __init__(self, folder: str, token: str):
        self.token = token
        self.folder = folder

    async def create_completion(
        self,
        prompt: str,
        temperature: float = 0.6,
        system_prompt: str = '',
        max_tokens: int = 2000,
        model: str = 'lite'
    ):
        if model == 'lite':
            final_model = f"gpt://{self.folder}/yandexgpt-lite/latest"
        else:
            final_model = model

        if system_prompt == '':
            message_list = [{"role": "user", "text": prompt}]
        else:
            message_list = [
                {"role": "system", "text": str(system_prompt)},
                {"role": "user", "text": prompt}
            ]

        headers = {
            "Authorization": "Api-Key " + self.token,
            "x-folder-id": self.folder
        }

        body = {
            "modelUri": final_model,
            "completionOptions": {
                "stream": False,
                "temperature": temperature,
                "maxTokens": str(max_tokens)
            },
            "messages": message_list
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://llm.api.cloud.yandex.net/foundationModels/v1/completion",
                headers=headers,
                content=json.dumps(body, ensure_ascii=False).encode("utf8")
            )

        try:
            result = response.json()['result']['alternatives'][0]['message']['text']
        except Exception:
            try:
                result = response.json()['error']['message']
            except Exception:
                result = response.text

        return result


# Функция-обёртка (async!)
async def ask_yandex_gpt(prompt: str, system_prompt: str = "") -> str:
    folder = os.getenv("YC_FOLDER_ID")
    token = os.getenv("YANDEX_TOKEN")

    if not folder or not token:
        return "Ошибка: не задан YC_FOLDER_ID или YANDEX_TOKEN в .env"

    gpt = YandexGPTLite(folder, token)
    return await gpt.create_completion(
        prompt,
        temperature=0.6,
        system_prompt=system_prompt
    )