from fastapi import APIRouter

from api import (
    articles,
    auth,
    docs,
    favorites,
    notifications,
    search,
    users,
    vacations,
)

main_router = APIRouter()

main_router.include_router(users.router)
main_router.include_router(articles.router)
main_router.include_router(docs.router)
main_router.include_router(vacations.router)
main_router.include_router(auth.router)
main_router.include_router(notifications.router)
main_router.include_router(search.router)
main_router.include_router(favorites.router)
