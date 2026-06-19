from fastapi import FastAPI

from app.api import auth, movies

app = FastAPI(title="Movie API", version="1.0.0")

app.include_router(auth.router)
app.include_router(movies.router)


@app.get("/")
def root():
    return {"message": "Movie API is running"}