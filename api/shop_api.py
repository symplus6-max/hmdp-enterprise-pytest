"""商铺模块 API 对象封装（对应后端 ShopController & ShopTypeController）。"""

from common.http_client import HttpClient


class ShopApi:
    def __init__(self, client: HttpClient) -> None:
        self.client = client

    def get_shop_by_id(self, shop_id: int, expected_status: int = 200) -> dict:
        return self.client.get(f"/shop/{shop_id}", expected_status=expected_status).json()

    def list_shop_types(self, expected_status: int = 200) -> dict:
        return self.client.get("/shop-type/list", expected_status=expected_status).json()

    def search_shop_by_name(self, name: str, current: int = 1, expected_status: int = 200) -> dict:
        return self.client.get(
            "/shop/of/name",
            params={"name": name, "current": current},
            expected_status=expected_status,
        ).json()

    def query_shop_by_type(
        self,
        type_id: int,
        current: int = 1,
        x: float | None = None,
        y: float | None = None,
        expected_status: int = 200,
    ) -> dict:
        params: dict = {"typeId": type_id, "current": current}
        if x is not None and y is not None:
            params["x"] = x
            params["y"] = y
        return self.client.get("/shop/of/type", params=params, expected_status=expected_status).json()
