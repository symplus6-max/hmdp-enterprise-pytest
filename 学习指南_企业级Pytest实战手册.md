
> 这套代码直接对照你本地 `D:\repository\hm-dianping-master` 的后端接口编写，采用企业里最标准的 **5 层分层架构**，学完之后你可以直接把这套骨架迁移回你原来的 `api_tests/` 仓库并推到 GitHub，写成简历项目。

---

## 一、企业级框架为什么长这样？（目录结构与各层职责）

```text
hmdp-enterprise-pytest/
├── pytest.ini                  # Pytest 全局配置（用例发现规则、日志格式、标签 markers）
├── requirements.txt            # 依赖清单
├── config/
│   └── settings.py             # 【配置层】统一管理 URL、Redis、测试账号，支持环境变量覆盖
├── common/
│   ├── http_client.py          # 【公共基础层】封装 requests.Session、代理绕过、Allure 请求/响应附件
│   ├── redis_helper.py         # 【公共基础层】读取短信验证码、校验缓存、检查 Token
│   └── data_loader.py          # 【公共基础层】读取 YAML 测试数据
├── api/                        # 【API 对象封装层】（对应 UI 自动化的 POM 思想）
│   ├── user_api.py             # 用户接口：发验证码、登录、登出、/user/me、签到
│   ├── shop_api.py             # 商铺接口：查商铺、分类、附近商铺 GEO
│   └── voucher_api.py          # 优惠券接口：查询、秒杀下单
├── data/
│   └── shop_cases.yaml         # 【测试数据层】把参数和预期结果从 Python 代码里抽离出来
└── testcases/                  # 【测试用例层】只写业务步骤和断言，不写底层 HTTP 细节
    ├── conftest.py             # 全局 Fixture（游客客户端、自动登录注入 Token）
    ├── test_auth.py            # 认证鉴权与登出失效测试
    ├── test_shop.py            # 商铺缓存与附近商铺 GEO 数据驱动测试
    ├── test_sign.py            # 签到与连续签到幂等性测试
    └── test_seckill.py         # 秒杀并发与“一人一单”验证
```

### 面试官问“你的测试框架是怎么分层的？”怎么答：
> “我按 **配置层（config）→ 基础工具层（common）→ 接口对象层（api）→ 测试数据层（data）→ 用例层（testcases）** 五层解耦。这样后端某个接口路径变了，我只需要改 `api/` 里的一行代码，所有用到它的测试用例不用动；新增边界用例只需要往 `data/*.yaml` 加几行数据，不用改脚本代码。”

---

## 二、怎么在本地跑起来？（3 分钟上手）

### 1. 打开项目 & 安装依赖
用 VS Code 打开桌面上的 `hmdp-enterprise-pytest` 文件夹，打开终端：
```powershell
python -m pip install -r requirements.txt
```

### 2. 启动黑马点评后端
确保你本机的 **MySQL、Redis** 和 **Spring Boot 后端（`127.0.0.1:8081`）** 已启动。

### 3. 按场景运行 Pytest
```powershell
# 1. 运行全部测试
pytest

# 2. 只跑冒烟用例（通过 pytest.ini 里的 markers 筛选）
pytest -m smoke

# 3. 只跑某个模块（例如只跑附近商铺、或只跑秒杀并发）
pytest testcases/test_shop.py
pytest testcases/test_seckill.py

# 4. 生成 Allure 测试报告（需已安装 allure 命令行）
pytest --alluredir=out/results --clean-alluredir
allure serve out/results
```

---

## 三、手把手带你学 5 个核心知识点（对照代码看）

### 知识点 1：`conftest.py` 与 `fixture` 作用域（面试必考！）
打开 `testcases/conftest.py`：
- `redis_client` 和 `auth_token` 使用了 `scope="session"`：**整个测试过程只登录 1 次**，拿到 Token 后缓存起来，后面 `test_auth.py`、`test_sign.py`、`test_seckill.py` 全部直接复用这个 Token，既快又不会反复注册垃圾账号。
- `anon_client` 和 `auth_client` 使用了 `scope="function"`：**每个测试函数拿到独立的客户端**，用例结束自动 `close()`，互不污染。

### 知识点 2：接口关联（怎么自动拿短信验证码登录？）
打开 `testcases/conftest.py` 的 `login_and_get_token()`：
1. 调用 `POST /user/code?phone=13800138000`，后端把随机 6 位验证码写入 Redis（Key 为 `login:code:13800138000`）。
2. 测试脚本通过 `RedisHelper.get_login_code()` 直接从 Redis 读出验证码。
3. 再调用 `POST /user/login` 换取 `token`，注入到 `HttpClient` 的 `authorization` 请求头中。

### 知识点 3：YAML 数据驱动（`@pytest.mark.parametrize`）
打开 `data/shop_cases.yaml` 和 `testcases/test_shop.py`：
- 我们把“正常 1 号商铺”、“不存在的 999999999 商铺”、“ID 为 0 边界值”全放在 YAML 里。
- `pytest` 会自动把 YAML 里的每条数据拆成一条独立的测试用例执行，在 Allure 报告里每条都有清晰的中文用例名（`allure.dynamic.title(case["case_name"])`）。

### 知识点 4：不止断言 HTTP 200（深层校验）
看看这两个例子：
- **在 `test_shop.py`**：不仅判断 `res["success"] is True`，还顺便查 Redis `cache:shop:1` 是否真的写入了缓存；查 `999999999` 时虽然 HTTP 也是 200，但必须断言 `res["success"] is False` 且 `errorMsg == "店铺不存在！"`。
- **在 `test_auth.py`**：登出后做**双重验证**——既查 Redis 里的 `login:token:...` 确实被删了，又再发一次 `/user/me` 确认返回 `HTTP 401`。

### 知识点 5：并发安全测试（`test_seckill.py`）
黑马点评最核心的亮点是优惠券秒杀。`test_seckill.py` 用 `ThreadPoolExecutor(max_workers=10)` 让**同一个用户同时发起 10 个并发请求**抢同一张券：
- **注意点**：每个线程内部单独创建 `HttpClient`，不共享 `requests.Session`（`Session` 不是线程安全的，这是面试加分细节！）。
- **核心断言**：`assert success_count <= 1`，确保分布式锁/Lua 脚本真的防住了“一人多单”。

---

## 四、留给你的 3 个动手练习（练完真正变成你的项目）

1. **练习 1（扩展 API 层）**：对照你后端的 `BlogController.java`，在 `api/` 下新建 `blog_api.py`，封装“查询热门探店笔记 `/blog/hot`”和“点赞 `/blog/like/{id}`”，并在 `testcases/` 下写一个 `test_blog.py`（验证点赞后再点一次变成取消点赞）。
2. **练习 2（补全 MySQL 校验）**：`requirements.txt` 里已经列了 `PyMySQL`，仿照 `common/redis_helper.py` 写一个 `common/mysql_helper.py`，在 `test_seckill.py` 抢券成功后去查 `tb_voucher_order` 表确认订单真的落库，并在测试结束后删掉测试订单、恢复库存。
3. **练习 3（接入你的 GitHub CI）**：把你练习写好的测试模块合并回 `D:\repository\hm-dianping-master\api_tests\`，推送到你的 GitHub，去 **GitHub Actions** 页面看着它自动跑绿并下载 `api-test-report`！

---

## 五、面试高频追问速查

| 面试官问 | 你可以直接这样答 |
| :--- | :--- |
| **接口返回 HTTP 200 就代表通过吗？** | 不代表。比如黑马点评里查不存在的商铺，HTTP 也是 200，但业务字段 `success=false`；而且我会进一步校验 Redis 缓存（`cache:shop:`）和数据库状态，登出后还会验证 Redis Token 已清除且后续请求返回 401。 |
| **接口之间有依赖（比如都要登录态）怎么处理？** | 通过 `conftest.py` 里的 `session` 级 `fixture` 统一完成发码 → 读 Redis 验证码 → 登录拿 Token，再注入到 `HttpClient` 请求头的 `authorization` 里，全局复用。 |
| **怎么做高并发 / 幂等性测试？** | 在 `test_seckill.py` 里用 `ThreadPoolExecutor` 并发发起多路请求，每个线程独立实例化 `HttpClient` 避免 `Session` 线程安全问题，最后统计成功订单数断言必须 `<= 1`。 |
| **为什么用 YAML 管理测试数据？** | 实现数据与代码解耦。增删改边界用例（如非法手机号、不存在的店铺 ID）只需改 `data/*.yaml`，配合 `@pytest.mark.parametrize` 自动生成多条独立用例和 Allure 报告条目。 |
