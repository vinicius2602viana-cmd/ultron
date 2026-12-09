
from fastapi import FastAPI
from datetime import datetime

app = FastAPI(
    title="Alexa Ultron",
    description="Minha assistente virtual pessoal",
    version="1.0.0"
)

@app.get("/")
def inicio():
    return {
        "assistente": "Alexa Ultron",
        "status": "online",
        "mensagem": "Ola! Estou pronta para ajudar."
    }

@app.get("/health")
def health():
    return {
        "status": "ok",
        "horario": datetime.now().isoformat()
    }
