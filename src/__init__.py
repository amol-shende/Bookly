from fastapi import FastAPI, status
from fastapi.responses import JSONResponse
from src.books.routes import book_router
from src.auth.routes import auth_router
from src.reviews.routes import review_router
from src.tags.routes import tag_router
from contextlib import asynccontextmanager
from src.db.main import init_db
from .errors import register_all_errors
from .middleware import register_middleware

@asynccontextmanager
async def life_span(app : FastAPI):
    print(f"server is starting...")
    from src.db.models import Book
    await init_db()
    yield
    print(f"server has been stopped...")

version = "v1"
version_prefix = f"/api/{version}"

app  = FastAPI(version=version,
               title="Bookly",
               description="A REST API for book review web service",
                license_info={"name": "MIT License", "url": "https://opensource.org/license/mit"},
                contact={
                            "name": "Amol Shende",
                            "url": "https://github.com/amol-shende",
                            "email": "amol.shende300@gmail.com"
                        },
                terms_of_service="httpS://example.com/tos",
                openapi_url=f"{version_prefix}/openapi.json",
                docs_url=f"{version_prefix}/docs",
                redoc_url=f"{version_prefix}/redoc"
               )

register_all_errors(app=app)
register_middleware(app=app)

app.include_router(book_router,prefix=f"/api/{version}/books",tags=['books'])
app.include_router(auth_router,prefix=f"/api/{version}/auth",tags=['auth'])
app.include_router(review_router,prefix=f'/api/{version}/reviews',tags=['review'])
app.include_router(tag_router, prefix=f'/api/{version}/tags', tags=['tags'])
