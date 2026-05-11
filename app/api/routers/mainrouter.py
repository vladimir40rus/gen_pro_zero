from fastapi import APIRouter
from app.api.routers import users, articles, comments,tags, favorites, profiles, feeds, stats

router = APIRouter()
router.include_router(users.router)
router.include_router(articles.router)
router.include_router(comments.router)
router.include_router(tags.router)
router.include_router(favorites.router)
router.include_router(profiles.router)
router.include_router(feeds.router)
router.include_router(stats.router)