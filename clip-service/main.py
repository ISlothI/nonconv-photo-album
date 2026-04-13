from __future__ import annotations

import io
from typing import List

from fastapi import FastAPI, File, UploadFile
from PIL import Image
from pydantic import BaseModel
from transformers import CLIPModel, CLIPProcessor

app = FastAPI(title="CLIP Embedding Service")

MODEL_NAME = "openai/clip-vit-base-patch32"
model: CLIPModel = None  # type: ignore[assignment]
processor: CLIPProcessor = None  # type: ignore[assignment]


@app.on_event("startup")
async def load_model() -> None:
    global model, processor
    model = CLIPModel.from_pretrained(MODEL_NAME)
    processor = CLIPProcessor.from_pretrained(MODEL_NAME)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "model_loaded": model is not None}


@app.post("/embed-image")
async def embed_image(file: UploadFile = File(...)) -> dict:
    """Return a 512-dim embedding for the uploaded image."""
    image_bytes = await file.read()
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    inputs = processor(images=image, return_tensors="pt")
    outputs = model.get_image_features(**inputs)
    embedding = outputs[0].detach().tolist()
    return {"embedding": embedding}


class TextsRequest(BaseModel):
    texts: List[str]


@app.post("/embed-texts")
async def embed_texts(req: TextsRequest) -> dict:
    """Return 512-dim embeddings for each text string."""
    inputs = processor(text=req.texts, return_tensors="pt", padding=True, truncation=True)
    outputs = model.get_text_features(**inputs)
    embeddings = outputs.detach().tolist()
    return {"embeddings": embeddings}
