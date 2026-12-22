"""商铺模块测试用例：YAML 数据驱动正反例、缓存验证与 Redis GEO 附近商铺查询。"""

import allure
import pytest

from api.shop_api import ShopApi
from common.data_loader import load_yaml
from common.http_client import HttpClient
from common.redis_helper import RedisHelper

SHOP_DATA = load_yaml("shop_cases.yaml")


@allure.epic("黑马点评接口自动化")
@allure.feature("商铺与附近商铺 GEO")
class TestShop:
    @pytest.mark.smoke
    @pytest.mark.shop
    @allure.title("商铺分类列表非空且字段完整")
    def test_shop_type_list(self, anon_client: HttpClient):
        shop_api = ShopApi(anon_client)
        res = shop_api.list_shop_types()
        assert res["success"] is True
        rows = res["data"]
        assert isinstance(rows, list) and len(rows) > 0
        assert all(item["id"] > 0 and item["name"].strip() for item in rows)

    @pytest.mark.shop
    @pytest.mark.parametrize(
        "case",
        SHOP_DATA["shop_detail_cases"],
        ids=[c["case_name"] for c in SHOP_DATA["shop_detail_cases"]],
    )
    def test_shop_detail_data_driven(self, anon_client: HttpClient, redis_client: RedisHelper, case: dict):
        allure.dynamic.title(case["case_name"])
        shop_api = ShopApi(anon_client)
        res = shop_api.get_shop_by_id(case["shop_id"])

        assert res["success"] is case["expected_success"]
        if case["expected_success"]:
            assert res["data"]["id"] == case["shop_id"]
            assert res["data"]["name"].strip()
            # 如果 Redis 可用，顺便校验商铺是否已写入缓存（不止断言 HTTP 200）
            if redis_client.ping():
                assert redis_client.get_shop_cache(case["shop_id"]) is not None
        else:
            assert res["errorMsg"] == case["expected_error_msg"]

    @pytest.mark.shop
    @pytest.mark.parametrize(
        "case",
        SHOP_DATA["nearby_shop_cases"],
        ids=[c["case_name"] for c in SHOP_DATA["nearby_shop_cases"]],
    )
    def test_nearby_shops_geo(self, anon_client: HttpClient, case: dict):
        allure.dynamic.title(case["case_name"])
        shop_api = ShopApi(anon_client)
        res = shop_api.query_shop_by_type(
            type_id=case["type_id"],
            current=case["current"],
            x=case["x"],
            y=case["y"],
        )
        assert res["success"] is True
        shops = res["data"]
        assert isinstance(shops, list)
        # 若传了经纬度且库中有 GEO 数据，校验返回结果结构合法
        if case["x"] is not None and shops:
            assert all("id" in s and "name" in s for s in shops)

    @pytest.mark.shop
    @pytest.mark.parametrize(
        "case",
        SHOP_DATA["search_name_cases"],
        ids=[c["case_name"] for c in SHOP_DATA["search_name_cases"]],
    )
    def test_search_shop_by_name(self, anon_client: HttpClient, case: dict):
        allure.dynamic.title(case["case_name"])
        shop_api = ShopApi(anon_client)
        res = shop_api.search_shop_by_name(name=case["keyword"])
        assert res["success"] is True
        assert isinstance(res["data"], list)

        if case["check_trim_consistent"]:
            trimmed_res = shop_api.search_shop_by_name(name=case["keyword"].strip())
            assert trimmed_res["success"] is True
            assert [s["id"] for s in res["data"]] == [s["id"] for s in trimmed_res["data"]], (
                "首尾空格模糊搜索结果与去除空格后不一致，请检查后端 LIKE 查询 trim() 清洗"
            )
