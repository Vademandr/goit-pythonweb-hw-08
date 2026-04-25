from fastapi import FastAPI

from src.api.contacts import router as contacts_router

app = FastAPI(
    title="Contacts API",
    description="REST API for managing contacts",
    version="1.0.0",
)

app.include_router(contacts_router)


@app.get("/")
async def healthcheck():
    return {"message": "Contacts API"}
