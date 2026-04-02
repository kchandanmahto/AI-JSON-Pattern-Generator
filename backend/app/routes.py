from fastapi import APIRouter, HTTPException
from app.services import run_pipeline

router = APIRouter()


@router.post("/generate")
def generate(payload: dict):

    try:
        result = run_pipeline(payload)

        # If pipeline returned error
        if result.get("status") == "error":
            raise HTTPException(status_code=400, detail=result["message"])

        return result

    except Exception as e:
        print("Route Error:", e)
        raise HTTPException(status_code=500, detail="Internal Server Error")