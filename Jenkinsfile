pipeline {
    agent any

    parameters {
        choice(
            name: 'TEST_SCOPE',
            choices: ['all', 'smoke', 'auth', 'shop', 'sign', 'seckill'],
            description: '选择要执行的 pytest 用例范围'
        )
        string(
            name: 'HMDP_URL',
            defaultValue: 'http://host.docker.internal:8081',
            description: '被测后端服务地址（Docker 内跑 Jenkins 时用 host.docker.internal 连宿主机）'
        )
        string(
            name: 'HMDP_REDIS_HOST',
            defaultValue: 'host.docker.internal',
            description: 'Redis 地址'
        )
    }

    triggers {
        // 每天凌晨 2 点自动巡检回归一次
        cron('H 2 * * *')
    }

    environment {
        HMDP_URL = "${params.HMDP_URL}"
        HMDP_REDIS_HOST = "${params.HMDP_REDIS_HOST}"
        PYTHONUNBUFFERED = '1'
    }

    stages {
        stage('检出代码') {
            steps {
                checkout scm
            }
        }

        stage('准备 Python 环境') {
            steps {
                sh '''
                    python3 -m venv .venv || true
                    . .venv/bin/activate
                    pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
                '''
            }
        }

        stage('执行接口自动化测试') {
            steps {
                sh '''
                    . .venv/bin/activate
                    mkdir -p out
                    if [ "${TEST_SCOPE}" = "all" ]; then
                        pytest --alluredir=out/allure-results --clean-alluredir --junitxml=out/junit.xml
                    else
                        pytest -m "${TEST_SCOPE}" --alluredir=out/allure-results --clean-alluredir --junitxml=out/junit.xml
                    fi
                '''
            }
        }
    }

    post {
        always {
            // 即使测试失败也必须收集 JUnit 与 Allure 产物，便于排查失败用例
            junit allowEmptyResults: true, testResults: 'out/junit.xml'
            archiveArtifacts artifacts: 'out/**/*', allowEmptyArchive: true
            // 如已在 Jenkins 安装 Allure 插件，可取消下面注释直接生成在线报告：
            // allure includeProperties: false, jdk: '', results: [[path: 'out/allure-results']]
        }
        failure {
            echo "自动化回归存在失败用例，请查看 out/junit.xml 或 Allure 报告详情。"
        }
    }
}
