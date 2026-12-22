"""认证与鉴权模块测试用例：覆盖未登录拦截、短信登录、Token 校验与登出失效。"""

import allure
import pytest

from api.user_api import UserApi
from common.http_client import HttpClient
from common.redis_helper import RedisHelper
from testcases.conftest import login_and_get_token


@allure.epic("黑马点评接口自动化")
@allure.feature("用户认证与鉴权")
class TestAuth:
    @pytest.mark.smoke
    @pytest.mark.auth
    @allure.title("游客访问个人中心应返回 HTTP 401")
    def test_guest_cannot_access_me(self, anon_client: HttpClient):
        user_api = UserApi(anon_client)
        user_api.get_me(expected_status=401)

    @pytest.mark.auth
    @allure.title("非法手机号请求验证码应返回业务失败")
    @pytest.mark.parametrize("invalid_phone", ["12345", "abcdefghijk", ""])
    def test_send_code_with_invalid_phone(self, anon_client: HttpClient, invalid_phone: str):
        user_api = UserApi(anon_client)
        res = user_api.send_code(invalid_phone)
        assert res["success"] is False
        assert res["errorMsg"] == "手机号格式错误！"

    @pytest.mark.smoke
    @pytest.mark.auth
    @allure.title("已登录用户携带 Token 访问个人中心应成功返回用户信息")
    def test_logged_in_user_me(self, auth_client: HttpClient):
        user_api = UserApi(auth_client)
        res = user_api.get_me(expected_status=200)
        assert res["success"] is True
        assert res["data"]["id"] > 0
        assert res["data"]["nickName"]

    @pytest.mark.auth
    @allure.title("登出后原 Token 应从 Redis 清除且访问受保护接口返回 401")
    def test_logout_invalidates_token(self, redis_client: RedisHelper):
        # 使用独立临时手机号登录，避免影响全局 session 级 auth_token
        temp_phone = "13800138099"
        token = login_and_get_token(temp_phone, redis_client)
        assert redis_client.has_login_token(token) is True

        client = HttpClient(token=token)
        try:
            user_api = UserApi(client)
            logout_res = user_api.logout()
            assert logout_res["success"] is True

            # 双重验证：Redis 中 Token 已删除 + 接口返回 401
            assert redis_client.has_login_token(token) is False
            user_api.get_me(expected_status=401)
        finally:
            client.close()
