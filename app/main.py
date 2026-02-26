from fastapi import FastAPI
from app.yandex_gpt import ask_yandex_gpt

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}

#Тест
@app.get("/test-gpt")
async def test_gpt(text: str = "Привет, как дела?"):
    """
    Тестовый эндпоинт для проверки YandexGPT
    Пример: http://localhost:8000/test-gpt?text=Расскажи анекдот
    """
    response = ask_yandex_gpt(text)
    return {"response": response}