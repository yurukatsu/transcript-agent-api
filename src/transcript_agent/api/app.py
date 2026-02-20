"""FastAPI application."""

from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI

from transcript_agent.api.routes import search, transcripts


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Load environment variables on startup
    load_dotenv()
    yield


app = FastAPI(
    title="Transcript API",
    description="Search and retrieve earnings call transcripts",
    version="0.1.0",
    lifespan=lifespan,
)

# Include routers
app.include_router(search.router, prefix="/api/v1")
app.include_router(transcripts.router, prefix="/api/v1")


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


def main():
    """Run the API server."""
    import uvicorn

    uvicorn.run("transcript_agent.api.app:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    main()
