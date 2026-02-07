from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import spotify, search, stream, download, youtube, combined

app = FastAPI(
    title="SpotLyte API",
    version="1.0"
)

# 👇 Allow your Next.js dev client
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(spotify.router)
app.include_router(search.router)
app.include_router(stream.router)
app.include_router(download.router)
app.include_router(youtube.router)
app.include_router(combined.router)

@app.get("/")
def home():
    return {"message": "SpotLyte API Running 🚀"}
