"""用户模块 API 对象封装（对应后端 UserController）。"""

from common.http_client import HttpClient


class UserApi:
    def __init__(self, client: HttpClient) -> None:
        self.client = client

    def send_code(self, phone: str, expected_status: int = 200) -> dict:
        return self.client.post("/user/code", params={"phone": phone}, expected_status=expected_status).json()

    def login(self, phone: str, code: str, expected_status: int = 200) -> dict:
        return self.client.post(
            "/user/login",
            json={"phone": phone, "code": code},
            expected_status=expected_status,
        ).json()

    def logout(self, expected_status: int = 200) -> dict:
        return self.client.post("/user/logout", expected_status=expected_status).json()

    def get_me(self, expected_status: int = 200) -> dict | None:
        resp = self.client.get("/user/me", expected_status=expected_status)
        if expected_status == 200:
            return resp.json()
        return None

    def sign(self, expected_status: int = 200) -> dict:
        return self.client.post("/user/sign", expected_status=expected_status).json()

    def sign_count(self, expected_status: int = 200) -> dict:
        return self.client.get("/user/sign/count", expected_status=expected_status).json()
