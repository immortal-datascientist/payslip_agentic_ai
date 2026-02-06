# main.py

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from routes.upload_attendance import router as upload_router

app = FastAPI()

# Static files (logo)
app.mount("/static", StaticFiles(directory="images"), name="static")

# Register routes
app.include_router(upload_router)
