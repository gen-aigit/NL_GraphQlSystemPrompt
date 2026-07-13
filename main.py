from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from src.service.query_service import generate_graph_query
import uvicorn
load_dotenv()

app = FastAPI(title="NL to Graph query conversion")


class QueryRequest(BaseModel):
    query: str


class QueryResponse(BaseModel):
    query: str | None
    explanation: str
    entities_used: list[str]


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/query", response_model=QueryResponse)
def query_conversion(request: QueryRequest) -> QueryResponse:
    try:
        print("Query",request.query)
        result = generate_graph_query(request.query)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return QueryResponse(**result)


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=True)

