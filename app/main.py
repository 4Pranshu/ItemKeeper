from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.database import create_db_and_tables
from app.exceptions import ItemNotFoundError, UserNotFoundError, UnauthorizedError, item_not_found_handler, \
    user_not_found_handler, unauthorized_handler, validation_error_handler, sqlalchemy_error_handler, \
    global_error_handler, duplicate_error_handler, DuplicateError, SQLAlchemyError
from app.routers import items, auth


@asynccontextmanager
async def lifespan(app: FastAPI):
    # runs on startup
    create_db_and_tables()
    yield
    # anything after yield runs on shutdown


app = FastAPI(title="Items API", version="1.0.0", lifespan=lifespan)

# ── Register Exception Handlers ───────────────────────────
app.add_exception_handler(ItemNotFoundError, item_not_found_handler)
app.add_exception_handler(UserNotFoundError, user_not_found_handler)
app.add_exception_handler(UnauthorizedError, unauthorized_handler)
app.add_exception_handler(RequestValidationError, validation_error_handler)
app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)
app.add_exception_handler(DuplicateError, duplicate_error_handler)
app.add_exception_handler(Exception, global_error_handler)

app.include_router(items.router)
app.include_router(auth.router)
