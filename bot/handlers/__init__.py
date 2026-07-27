from aiogram import Router
from .start import router as start_router
from .currency import router as currency_router
from .converter import router as converter_router
from .crypto import router as crypto_router
from .calculators import router as calculators_router
from .admin import router as admin_router

def setup_routers() -> Router:
    main_router = Router()
    main_router.include_router(start_router)
    main_router.include_router(currency_router)
    main_router.include_router(converter_router)
    main_router.include_router(crypto_router)
    main_router.include_router(calculators_router)
    main_router.include_router(admin_router)
    return main_router
