from typing import Final

from aiogram import Router

from . import start, register, feedback, catalog, video, recipes, news, handout, calculator

router: Final[Router] = Router(name=__name__)
router.include_routers(
    start.router,
    register.router,
    feedback.router,
    catalog.router,
    video.router,
    recipes.router,
    news.router,
    handout.router,
    calculator.router
)
