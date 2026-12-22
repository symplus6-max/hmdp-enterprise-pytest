FROM python:3.11-slim

WORKDIR /app

# 先单独复制依赖文件，利用 Docker 分层缓存
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

COPY . .

# 默认执行全量测试并输出 Allure 原始结果到 /app/out/allure-results
CMD ["pytest", "--alluredir=out/allure-results", "--clean-alluredir"]
