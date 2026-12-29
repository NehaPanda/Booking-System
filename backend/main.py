#Helps manage actions that happen when the application starts and shuts down.
from contextlib import asynccontextmanager

from fastapi import FastAPI
#Allows your frontend and backend to communicate when they run on different origins (domains or ports).
from fastapi.middleware.cors import CORSMiddleware

from backend.db.database import Base, engine
from backend.models.event import Event  # noqa: F401
from backend.models.user import User  # noqa: F401
from backend.routers import auth, events,bookings

#It checks the registered SQLAlchemy models and creates their database tables if they don't already exist.
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="EventBook API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# include_router() connects these API groups to your main FastAPI application.

# Without including a router, its endpoints won't be registered in the application.
app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}