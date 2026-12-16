from fastapi import APIRouter

from app.api.routes import gcp_certificates, login, protocol_team, protocols, secretary, users, utils

api_router = APIRouter()
api_router.include_router(login.router)
api_router.include_router(users.router)
api_router.include_router(protocols.router)
api_router.include_router(protocol_team.router)
api_router.include_router(gcp_certificates.router)
api_router.include_router(utils.router)
api_router.include_router(secretary.router)
