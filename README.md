# 黑马点评接口自动化测试框架（Pytest + Requests + Redis + Allure）

针对黑马点评后端服务（登录鉴权、商铺缓存与 GEO、BitMap 签到、秒杀并发控制）编写的 Python 接口自动化测试工程。

## 目录结构

```text
hmdp-enterprise-pytest/
├── config/settings.py          # 环境配置（支持 HMDP_URL / HMDP_REDIS_HOST 等环境变量覆盖）
├── common/
│   ├── http_client.py          # 统一 HTTP 客户端（Session、Token 注入、本地代理绕过、Allure 附件）
│   ├── redis_helper.py         # Redis 辅助校验（读验证码、Token 校验、商铺缓存校验）
│   └── data_loader.py          # YAML 测试数据加载
├── api/                        # 接口对象封装（user_api / shop_api / voucher_api）
├── data/shop_cases.yaml        # 商铺查询与模糊搜索边界数据
├── testcases/
│   ├── conftest.py             # session 级登录态复用与 function 级客户端隔离
│   ├── test_auth.py            # 登录、401 拦截、登出 Redis Token 清理双重验证
│   ├── test_shop.py            # YAML 数据驱动、缓存写入、GEO 附近商铺与模糊查询边界
│   ├── test_sign.py            # Redis BitMap 签到与重复签到幂等性
│   └── test_seckill.py         # ThreadPoolExecutor 10 并发秒杀与“一人一单”防超卖校验
├── pytest.ini                  # markers 标签定义（smoke / auth / shop / sign / seckill）
├── Dockerfile                  # 测试运行镜像定义
└── Jenkinsfile                 # Jenkins CI 声明式流水线（支持手动参数化与每日凌晨定时回归）
```

## 本地运行

```powershell
pip install -r requirements.txt
pytest
pytest -m smoke
pytest --alluredir=out/allure-results --clean-alluredir
```

## Docker 运行（连接宿主机后端与 Redis）

```bash
docker build -t hmdp-pytest:v1 .
docker run --rm \
  -e HMDP_URL=http://host.docker.internal:8081 \
  -e HMDP_REDIS_HOST=host.docker.internal \
  -v $(pwd)/out:/app/out \
  hmdp-pytest:v1
```
