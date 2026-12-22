"""全局环境配置模块，支持通过环境变量覆盖，便于本地与 CI/CD 无缝切换。"""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    base_url: str = os.getenv("HMDP_URL", "http://127.0.0.1:8081").rstrip("/")
    request_timeout: tuple = (4, 12)  # (连接超时秒数, 读取超时秒数)

    # Redis 配置（用于获取短信验证码、校验缓存与清理测试数据）
    redis_host: str = os.getenv("HMDP_REDIS_HOST", "127.0.0.1")
    redis_port: int = int(os.getenv("HMDP_REDIS_PORT", "6379"))
    redis_password: str | None = os.getenv("HMDP_REDIS_PASSWORD") or None
    redis_db: int = int(os.getenv("HMDP_REDIS_DB", "0"))

    # 默认测试账号与测试数据（可通过环境变量覆盖）
    test_phone: str = os.getenv("HMDP_TEST_PHONE", "13800138000")
    seckill_voucher_id: int = int(os.getenv("HMDP_VOUCHER_ID", "1"))


settings = Settings()
