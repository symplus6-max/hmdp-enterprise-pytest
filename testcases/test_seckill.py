"""优惠券秒杀并发测试：验证高并发下“一人一单”幂等性与防超卖机制。"""

from concurrent.futures import ThreadPoolExecutor, as_completed

import allure
import pytest

from api.voucher_api import VoucherApi
from common.http_client import HttpClient
from config.settings import settings


@allure.epic("黑马点评接口自动化")
@allure.feature("优惠券秒杀与并发控制")
class TestSeckill:
    @pytest.mark.seckill
    @allure.title("未登录用户抢购秒杀券应返回 401")
    def test_seckill_requires_login(self, anon_client: HttpClient):
        anon_client.post(f"/voucher-order/seckill/{settings.seckill_voucher_id}", expected_status=401)

    @pytest.mark.seckill
    @allure.title("同一用户 10 并发同时秒杀同一张优惠券，最多只能成功 1 单（一人一单校验）")
    def test_seckill_one_order_per_user_concurrency(self, auth_token: str):
        concurrency = 10
        voucher_id = settings.seckill_voucher_id

        def send_seckill_request() -> dict:
            # 每个线程使用独立的 HttpClient，避免 requests.Session 跨线程共享产生竞争
            client = HttpClient(token=auth_token)
            try:
                return VoucherApi(client).seckill_voucher(voucher_id, expected_status=200)
            finally:
                client.close()

        results: list[dict] = []
        with allure.step(f"发起 {concurrency} 个并发线程同时请求秒杀接口"):
            with ThreadPoolExecutor(max_workers=concurrency) as pool:
                futures = [pool.submit(send_seckill_request) for _ in range(concurrency)]
                for fut in as_completed(futures):
                    results.append(fut.result())

        success_count = sum(1 for r in results if r.get("success") is True)
        fail_msgs = [r.get("errorMsg") for r in results if not r.get("success")]

        allure.attach(
            f"总请求数: {concurrency}\n成功数: {success_count}\n失败原因分布: {fail_msgs}",
            name="并发秒杀结果汇总",
            attachment_type=allure.attachment_type.TEXT,
        )

        # 核心断言：同一用户并发抢同一张券，成功订单数绝对不能超过 1
        assert success_count <= 1, f"发生一人多单 Bug！成功次数={success_count}, 结果={results}"
