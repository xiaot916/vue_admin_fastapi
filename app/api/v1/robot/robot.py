import ssl
import httpx
import logging
from fastapi import APIRouter, Query, HTTPException
from app.schemas.base import Fail, Success, SuccessExtra
from typing import Optional

logger = logging.getLogger(__name__)
router = APIRouter()

async def fetch_yingdao_apps(page: int = 1, size: int = 30, name: Optional[str] = None):
    """获取影刀应用列表的通用函数"""
    headers = {
        "Host": "api.winrobot360.com",
        "timezone": "+08:00",
        "Accept-Language": "zh-CN,zh;q=1",
        "Authorization": "bearer e7dff026-32be-4914-879f-7c428645c4db",
        "Accept": "application/json, text/json, text/x-json, text/javascript, application/xml, text/xml",
        "User-Agent": "RestSharp/107.3.0.0",
        "Content-Type": "application/json; charset=utf-8"
    }

    payload = {
        "groupId": None,
        "name": name or "",
        "pageType": 1,
        "pageDTO": {
            "page": page,
            "size": size
        },
        "sortBy": "4"
    }

    url = "https://api.winrobot360.com/api/client/app/develop/list"

    # 创建不验证证书的SSL上下文
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                url,
                headers=headers,
                json=payload,
                timeout=10.0,
                verify=ssl_context  # 使用自定义SSL上下文
            )
            response.raise_for_status()
            return response.json()
    except httpx.HTTPStatusError as e:
        logger.error(f"影刀API请求失败，状态码: {e.response.status_code}")
        raise HTTPException(status_code=502, detail="影刀服务请求失败")
    except Exception as e:
        logger.error(f"请求影刀API时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail="内部服务器错误")


@router.get("/list", summary="查看影刀应用列表")
async def list_yingdao_apps(
        page: int = Query(1, description="页码"),
        size: int = Query(30, description="每页数量"),
        name: Optional[str] = Query(None, description="应用名称筛选")
):
    """
    获取影刀RPA应用列表
    """
    logger.info(f"接收到请求: page={page}, size={size}, name={name}")
    try:
        result = await fetch_yingdao_apps(page=page, size=size, name=name)
        logger.info(f"成功获取到数据: total={result.get('total', 0)}")
        return SuccessExtra(
            data=result.get("data", []),
            total=result.get("total", 0),
            page=page,
            page_size=size
        )
    except HTTPException as e:
        logger.error(f"HTTP异常: {e.detail}")
        raise e
    except Exception as e:
        logger.error(f"获取影刀应用列表时发生未预期错误: {str(e)}")
        return Fail(msg="获取应用列表失败")
