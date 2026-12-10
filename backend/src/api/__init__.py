from fastapi import APIRouter

from api import articles, auth, docs, users, vacations

main_router = APIRouter()

main_router.include_router(users.router)
main_router.include_router(articles.router)
main_router.include_router(docs.router)
main_router.include_router(vacations.router)
main_router.include_router(auth.router)
