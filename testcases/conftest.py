"""Pytest 全局 Fixture 定义：管理客户端会话、Redis 连接与自动登录鉴权。"""

import pytest

from api.user_api import UserApi
from common.http_client import HttpClient
from common.redis_helper import RedisHelper
from config.settings import settings


@pytest.fixture(scope="session")
def redis_client():
    """全局 Redis 客户端（会话级复用，结束时自动关闭）。"""
    helper = RedisHelper()
    yield helper
    helper.close()


@pytest.fixture(scope="function")
def anon_client():
    """未登录的游客 HTTP 客户端。"""
    client = HttpClient()
    yield client
    client.close()


def login_and_get_token(phone: str, redis_client: RedisHelper) -> str:
    """辅助函数：发送短信验证码 -> 从 Redis 读取验证码 -> 登录并返回 Token。"""
    if not redis_client.ping():
        pytest.skip("Redis 未连接，跳过需要短信验证码登录的用例（请先启动 Redis）")

    temp_client = HttpClient()
    try:
        user_api = UserApi(temp_client)
        code_res = user_api.send_code(phone)
        assert code_res["success"] is True, f"发送验证码失败: {code_res}"

        code = redis_client.get_login_code(phone)
        assert code, f"Redis 中未找到验证码，请检查 Key={RedisHelper.LOGIN_CODE_KEY}{phone}"

        login_res = user_api.login(phone=phone, code=code)
        assert login_res["success"] is True, f"登录失败: {login_res}"
        token = login_res["data"]
        assert isinstance(token, str) and token.strip(), f"返回 Token 异常: {login_res}"
        return token
    finally:
        temp_client.close()


@pytest.fixture(scope="session")
def auth_token(redis_client: RedisHelper) -> str:
    """会话级登录 Token：整个测试会话只登录一次，供所有需要鉴权的用例复用。"""
    return login_and_get_token(settings.test_phone, redis_client)


@pytest.fixture(scope="function")
def auth_client(auth_token: str):
    """已携带 authorization 请求头的登录态客户端。"""
    client = HttpClient(token=auth_token)
    yield client
    client.close()
