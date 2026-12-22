"""企业级 HTTP 客户端封装：统一 Session、代理绕过、日志记录与 Allure 报告挂载。"""

import json
import logging
from typing import Any
from urllib.parse import urlsplit

import allure
import requests

from config.settings import settings

logger = logging.getLogger("http_client")


class HttpClient:
    """封装 requests.Session，提供统一的请求发送、Token 管理与 Allure 附件记录。"""

    def __init__(self, base_url: str | None = None, token: str | None = None) -> None:
        self.base_url = (base_url or settings.base_url).rstrip("/")
        self.session = requests.Session()
        # 访问本机回环地址时绕过系统 HTTP 代理，防止公司/个人代理拦截导致 502/超时
        if urlsplit(self.base_url).hostname in {"localhost", "127.0.0.1", "::1"}:
            self.session.trust_env = False  # 无视系统代理设置
        if token:
            self.set_token(token)

    def set_token(self, token: str) -> None:
        """设置登录态 Token（黑马点评后端通过请求头 authorization 校验）。"""
        self.session.headers.update({"authorization": token})

    def clear_token(self) -> None:
        """清除登录态 Token。"""
        self.session.headers.pop("authorization", None)

    def request(
        self,
        method: str,
        path: str,
        expected_status: int | None = 200,
        **kwargs: Any,
    ) -> requests.Response:
        """发送 HTTP 请求并自动记录日志和 Allure 请求/响应详情。"""
        url = f"{self.base_url}{path}"
        kwargs.setdefault("timeout", settings.request_timeout)
        kwargs.setdefault("allow_redirects", False)  # 不允许自动重定向

        step_title = f"{method.upper()} {path}"
        with allure.step(step_title):
            logger.info("-> %s %s | params=%s | json=%s", method.upper(), url, kwargs.get("params"), kwargs.get("json"))
            resp = self.session.request(method=method.upper(), url=url, **kwargs)
            logger.info("<- HTTP %s (%.3fs) | body=%s", resp.status_code, resp.elapsed.total_seconds(), resp.text[:300])

            req_detail = {
                "method": method.upper(),
                "url": url,
                "params": kwargs.get("params"),
                "json": kwargs.get("json"),
            }
            allure.attach(
                json.dumps(req_detail, ensure_ascii=False, indent=2),
                name="请求信息",
                attachment_type=allure.attachment_type.JSON,
            )
            allure.attach(
                f"HTTP {resp.status_code} ({resp.elapsed.total_seconds():.3f}s)\n{resp.text}",
                name="响应信息",
                attachment_type=allure.attachment_type.TEXT,
            )

            if expected_status is not None:
                assert resp.status_code == expected_status, (
                    f"期望 HTTP {expected_status}，实际返回 {resp.status_code}，响应体: {resp.text}"
                )
            return resp

    def get(self, path: str, expected_status: int | None = 200, **kwargs: Any) -> requests.Response:
        return self.request("GET", path, expected_status=expected_status, **kwargs)

    def post(self, path: str, expected_status: int | None = 200, **kwargs: Any) -> requests.Response:
        return self.request("POST", path, expected_status=expected_status, **kwargs)

    def put(self, path: str, expected_status: int | None = 200, **kwargs: Any) -> requests.Response:
        return self.request("PUT", path, expected_status=expected_status, **kwargs)

    def close(self) -> None:
        self.session.close()
