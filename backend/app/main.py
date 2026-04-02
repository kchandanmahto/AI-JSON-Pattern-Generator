from fastapi import FastAPI
from app.routes import router

app = FastAPI(
    title="AI JSON Generator",
    version="1.0.0",
    description="Generate questions using AI with strict JSON schema"
)

# Routes
app.include_router(router, prefix="/api")


# Health check
@app.get("/")
def home():
    return {"status": "running", "message": "Backend is live 🚀"}