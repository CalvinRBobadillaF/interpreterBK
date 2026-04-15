import deepl # La librería que encontraste
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializamos el cliente de DeepL una sola vez
# La librería detectará si es Free o Pro automáticamente por la Key
DEEPL_API_KEY = os.getenv("DEEPL_API_KEY")
translator = deepl.Translator(DEEPL_API_KEY) if DEEPL_API_KEY else None

class TranslationRequest(BaseModel):
    text: str
    source_lang: str = "EN"
    target_lang: str = "ES"

@app.post("/api/translate") # Asegúrate que esto coincida con tu fetch de React
async def translate(request: TranslationRequest):
    if not translator:
        raise HTTPException(status_code=500, detail="API Key no configurada")
    
    try:
        # La magia ocurre aquí: no hay que configurar URLs manuales
        result = translator.translate_text(
            request.text, 
            target_lang=request.target_lang.upper() if request.target_lang.upper() != "EN" else "EN-US",
            source_lang=request.source_lang.upper() if request.source_lang else None
        )
        return {"translated_text": result.text}
        
    except deepl.AuthorizationException:
        raise HTTPException(status_code=403, detail="Error de Autorización: Revisa tu API Key")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
        

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)