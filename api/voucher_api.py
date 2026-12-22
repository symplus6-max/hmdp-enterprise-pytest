"""优惠券与秒杀模块 API 对象封装（对应后端 VoucherController & VoucherOrderController）。"""

from common.http_client import HttpClient


class VoucherApi:
    def __init__(self, client: HttpClient) -> None:
        self.client = client

    def list_vouchers_by_shop(self, shop_id: int, expected_status: int = 200) -> dict:
        return self.client.get(f"/voucher/list/{shop_id}", expected_status=expected_status).json()

    def seckill_voucher(self, voucher_id: int, expected_status: int | None = 200) -> dict:
        return self.client.post(f"/voucher-order/seckill/{voucher_id}", expected_status=expected_status).json()
