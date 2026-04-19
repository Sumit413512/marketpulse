from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from routes import router
import json
import math

class SafeJSONResponse(Response):
    media_type = "application/json"

    def render(self, content) -> bytes:
        def clean(obj):
            if isinstance(obj, float):
                if math.isnan(obj) or math.isinf(obj):
                    return 0.0
                return obj
            if isinstance(obj, dict):
                return {k: clean(v) for k, v in obj.items()}
            if isinstance(obj, list):
                return [clean(i) for i in obj]
            return obj
        return json.dumps(clean(content)).encode("utf-8")

app = FastAPI(
    title="MarketPulse API",
    description="Real-time NSE stock analytics API",
    version="1.0.0",
    default_response_class=SafeJSONResponse
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(router)

@app.get("/")
def root():
    return {"message": "MarketPulse API is running", "docs": "/docs", "status": "ok"}