"""用户签到与连续签到统计测试用例（基于 Redis BitMap）。"""

import allure
import pytest

from api.user_api import UserApi
from common.http_client import HttpClient


@allure.epic("黑马点评接口自动化")
@allure.feature("用户签到 (Redis BitMap)")
class TestSign:
    @pytest.mark.sign
    @allure.title("未登录用户签到应返回 401")
    def test_sign_requires_login(self, anon_client: HttpClient):
        anon_client.post("/user/sign", expected_status=401)

    @pytest.mark.sign
    @allure.title("已登录用户当日签到后，连续签到天数应至少为 1（含重复签到幂等性）")
    def test_user_sign_and_count(self, auth_client: HttpClient):
        user_api = UserApi(auth_client)

        with allure.step("第一次执行当日签到"):
            res1 = user_api.sign()
            assert res1["success"] is True

        with allure.step("查询连续签到天数，断言 >= 1"):
            count_res1 = user_api.sign_count()
            assert count_res1["success"] is True
            days1 = count_res1["data"]
            assert isinstance(days1, int) and days1 >= 1

        with allure.step("同一天重复签到（幂等性验证），连续签到天数不应重复累加"):
            res2 = user_api.sign()
            assert res2["success"] is True
            count_res2 = user_api.sign_count()
            assert count_res2["success"] is True
            assert count_res2["data"] == days1
