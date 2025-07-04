# app/api/v1/robot/__init__.py 应该是这样
from fastapi import APIRouter
from .robot import router

robot_router = APIRouter()
robot_router.include_router(router, tags=["影刀应用模块"])

__all__ = ["robot_router"]
