from typing import Final

from aiogram import Router

from . import apanel

router: Final[Router] = Router(name=__name__)
router.include_routers(
    apanel.router,
)
