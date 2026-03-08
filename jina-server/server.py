from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Union
from sentence_transformers import SentenceTransformer
import os

app = FastAPI(title="Local Jina Embeddings API")

MODEL_ID = os.getenv("MODEL_ID", "jinaai/jina-embeddings-v3")
print(f"Loading model: {MODEL_ID}")

# Load model with trust_remote_code=True required for Jina v3
model = SentenceTransformer(MODEL_ID, trust_remote_code=True)

class EmbeddingRequest(BaseModel):
    input: Union[str, List[str]]
    
class EmbeddingResponse(BaseModel):
    model: str
    data: List[dict]

@app.post("/embed", response_model=EmbeddingResponse)
async def generate_embeddings(request: EmbeddingRequest):
    try:
        inputs = [request.input] if isinstance(request.input, str) else request.input
        # Generate embeddings
        embeddings = model.encode(inputs)
        
        # Format response
        data = []
        for i, emb in enumerate(embeddings):
            data.append({
                "object": "embedding",
                "embedding": emb.tolist(),
                "index": i
            })
            
        return EmbeddingResponse(model=MODEL_ID, data=data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {"status": "healthy", "model": MODEL_ID}
