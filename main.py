import os
import secrets
from datetime import datetime

from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from openai import AsyncOpenAI, APIError

app = FastAPI(
    title="Alexa Ultron",
    description="Assistente virtual pessoal com inteligência artificial",
    version="2.0.0"
)

security = HTTPBearer()

SYSTEM_PROMPT = """
Você é Alexa Ultron, uma assistente virtual pessoal.
Seu idioma principal é português brasileiro.
Seja educada, inteligente, objetiva e natural.
Responda como uma assistente de voz.
Use frases claras e evite respostas excessivamente longas.
Ajude o usuário com dúvidas, organização, planejamento
e tarefas do cotidiano.
Não diga que executou ações externas se não tiver
realmente executado essas ações.
"""

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)

async def verificar_token(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token_correto = os.getenv("ALEXA_API_TOKEN")

    if not token_correto:
        raise HTTPException(
            status_code=503,
            detail="Token da Alexa não configurado."
        )

    if not secrets.compare_digest(
        credentials.credentials, token_correto
    ):
        raise HTTPException(
            status_code=401,
            detail="Acesso não autorizado."
        )

@app.get("/")
async def inicio():
    return {
        "assistente": "Alexa Ultron",
        "status": "online",
        "mensagem": "Olá! Estou pronta para conversar."
    }

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "openai_configurada": bool(os.getenv("OPENAI_API_KEY")),
        "horario": datetime.now().isoformat()
    }

@app.post("/chat")
async def conversar(
    request: ChatRequest,
    token: str = Depends(verificar_token)
):
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="Inteligência artificial não configurada."
        )

    try:
        client = AsyncOpenAI(api_key=api_key)

        resposta = await client.responses.create(
            model="gpt-4.1-mini",
            instructions=SYSTEM_PROMPT,
            input=request.message
        )

        return {
            "assistente": "Alexa Ultron",
            "resposta": resposta.output_text
        }

    except APIError:
        raise HTTPException(
            status_code=502,
            detail="Não foi possível obter resposta da inteligência artificial."
        )
