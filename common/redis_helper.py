"""Redis 辅助工具：用于读取短信验证码、校验缓存/签到 BitMap 及清理测试数据。"""

from __future__ import annotations

import logging
from typing import Optional

import redis

from config.settings import settings

logger = logging.getLogger("redis_helper")


class RedisHelper:
    """封装黑马点评常用 Redis Key 操作（对应后端 RedisConstants.java）。"""

    LOGIN_CODE_KEY = "login:code:"
    LOGIN_USER_KEY = "login:token:"
    CACHE_SHOP_KEY = "cache:shop:"
    USER_SIGN_KEY = "sign:"
    SECKILL_STOCK_KEY = "seckill:stock:"

    def __init__(self) -> None:
        self._client = redis.Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            password=settings.redis_password,
            db=settings.redis_db,
            decode_responses=True,
            socket_connect_timeout=3,
        )

    def ping(self) -> bool:
        try:
            return bool(self._client.ping())
        except redis.RedisError as exc:
            logger.warning("Redis 连接不可用: %s", exc)
            return False

    def get_login_code(self, phone: str) -> Optional[str]:
        """读取后端写入的短信验证码。"""
        return self._client.get(f"{self.LOGIN_CODE_KEY}{phone}")

    def has_login_token(self, token: str) -> bool:
        """检查用户登录 Token 是否仍存在于 Redis 中。"""
        return self._client.exists(f"{self.LOGIN_USER_KEY}{token}") == 1

    def get_shop_cache(self, shop_id: int) -> Optional[str]:
        """检查商铺缓存是否存在。"""
        return self._client.get(f"{self.CACHE_SHOP_KEY}{shop_id}")

    def delete_key(self, key: str) -> None:
        self._client.delete(key)

    def close(self) -> None:
        self._client.close()
