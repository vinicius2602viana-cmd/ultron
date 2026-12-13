
import os
from datetime import datetime
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from openai import AsyncOpenAI, APIError

app = FastAPI(
    title="Ultron",
    description="Assistente virtual pessoal com inteligência artificial",
    version="2.0.0"
)

SYSTEM_PROMPT = """
Você é Ultron, um assistente virtual pessoal.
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


@app.get("/")
async def inicio():
    arquivo = Path(__file__).parent / "index.html"

    if not arquivo.exists():
        raise HTTPException(
            status_code=404,
            detail="Arquivo index.html não encontrado."
        )

    return FileResponse(arquivo)


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "openai_configurada": bool(os.getenv("OPENAI_API_KEY")),
        "horario": datetime.now().isoformat()
    }


@app.post("/chat")
async def conversar(request: ChatRequest):
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="Inteligência artificial não configurada."
        )

    try:
        client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1"
        )

        resposta = await client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": request.message}
            ]
        )

        return {
            "assistente": "Ultron",
            "resposta": resposta.choices[0].message.content
        }

    except APIError as e:
        print(
            f"ERRO OPENAI: {type(e).__name__} | "
            f"status={getattr(e, 'status_code', None)} | "
            f"request_id={getattr(e, 'request_id', None)} | "
            f"mensagem={e}"
        )
        raise HTTPException(
            status_code=502,
            detail="Erro na comunicação com a inteligência artificial."
        
@app.post("/transcribe")
async def transcrever(request: Request):
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="Chave da Groq não configurada."
        )

    audio = await request.body()

    if not audio:
        raise HTTPException(
            status_code=400,
            detail="Nenhum áudio recebido."
        )

    if len(audio) > 25 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Áudio muito grande."
        )

    try:
        client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1"
        )

        resultado = await client.audio.transcriptions.create(
            file=("audio.webm", audio, "audio/webm"),
            model="whisper-large-v3-turbo",
            language="pt"
        )

        return {"text": resultado.text}

    except APIError as e:
        print(f"ERRO NA TRANSCRIÇÃO: {e}")
        raise HTTPException(
            status_code=502,
            detail="Não foi possível transcrever o áudio."
        )

        )
