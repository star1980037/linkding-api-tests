# linkding REST API 自动化测试

[![API Tests](https://github.com/star1980037/linkding-api-tests/actions/workflows/tests.yml/badge.svg)](https://github.com/star1980037/linkding-api-tests/actions/workflows/tests.yml)

基于 **Python + pytest + requests + Allure**，对开源书签管理项目 [linkding](https://github.com/sissbruecker/linkding) 的 REST API 进行的接口自动化测试实践。

- 被测版本：linkding **v1.47.0**（SQLite，Docker 部署）
- 自动化用例：**31 条，31 passed**
- 接口覆盖：**23 个接口操作**，覆盖 bookmarks / tags / bundles / assets 4 类资源
- 测试报告：Allure（allure-pytest 2.16.2 + Allure 2.46.2）
- 数据层校验：接口响应断言 + SQLite 数据库断言
- 持续集成：GitHub Actions（push 自动运行 + 每日定时运行 + 手动触发）

## 项目背景

linkding 是一个开源自托管的书签管理工具。本项目**不是** linkding 的开发项目，而是把它当作用真实开源系统完成的接口自动化测试实践。

测试目标：

1. 验证书签核心业务规则（增删改查、重复 URL、归档、标签、搜索分页）；
2. 验证鉴权与异常输入的返回符合预期；
3. 验证接口返回成功时，数据确实写入了数据库；
4. 用 fixture 保证测试数据自动创建、自动清理，用例可重复执行；
5. 产出 Allure 报告、持续集成和测试总结。

## 测试范围与用例分布

| 模块 | 主要覆盖点 | 用例数 |
|---|---|---:|
| 鉴权 | 无 Token、错误 Token、错误认证方式、写操作未登录 | 5 |
| 书签功能 | 创建/查询/更新/删除、重复 URL 更新、归档/取消归档 | 10 |
| 校验与异常 | URL 缺失/为空/非法、书签不存在时 GET/PATCH/DELETE 返回 404、PUT 缺少必填字段 | 6 |
| 搜索与分页 | 按关键字搜索、无匹配返回空、limit/offset 分页与 next | 3 |
| 标签 | 创建带标签书签自动建标签、标签创建/查询/删除 | 2 |
| Bundles | 创建/列表/详情/修改/删除、缺少 name 返回 400 | 2 |
| Assets | 上传、列表、详情、下载内容校验、删除 | 1 |
| 数据库一致性 | 创建后查库、PATCH 后查库 | 2 |
| **合计** | | **31** |

### 测试设计要点

- **正向 + 反向用例**：合法操作期望成功，非法输入期望 4xx 被拒绝。
- **等价类 / 边界值 / 错误推测**：例如 `url` 字段的缺失、空字符串、非法格式。
- **状态一致性**：`archive`/`unarchive` 返回 `204` 后，再查询 `is_archived` 和归档列表确认状态。
- **不只信接口返回**：删除后再查询应为 404；关键写操作再用 SQLite 查询数据库确认。
- **数据隔离**：用 `uuid` 生成唯一 URL/标题/标签；`yield` fixture 和 `try/finally` 保证测试后清理。
- **探索测试**：不确定的接口行为先用 `explore/` 中的脚本观察，再把确认后的预期写成断言。

### 测试中的观察

- 用重复 URL 创建书签时，接口仍返回 `201`，但返回同一个 `id`，列表 `count` 不增加，标题/描述被更新。
- `archive` / `unarchive` 返回 `204`（无返回体），状态变化通过后续 GET 验证。
- 删除书签**不会**自动删除标签，因此清理测试数据时需要单独删除标签。
- 待确认观察：上传 20 字节的文本附件时接口返回的 `file_size=74`，该字段含义需要进一步确认，目前未对其做断言。

## 目录结构

```text
linkding-api-tests/
├─ conftest.py                  # 公共 fixture：鉴权头、bookmark、bookmark_factory
├─ test_*.py                    # 31 条接口自动化用例（14 个测试模块）
├─ explore/                     # 探索脚本：首次调用、重复 URL、标签/归档、附件
├─ docs/
│  ├─ test-plan.md              # 一页纸测试计划
│  └─ test-report.md            # 测试总结报告
├─ requirements.txt
├─ .gitignore
└─ README.md
```

## 运行方法

### 1. 启动被测系统

需要 Docker Desktop。在 PowerShell 中运行（首次会拉取镜像）：

```powershell
docker run -d --name linkding -p 9090:9090 `
  -v "C:\Users\lixin\Desktop\linkding-data:/etc/linkding/data" `
  -e "LD_SUPERUSER_NAME=admin" `
  -e "LD_SUPERUSER_PASSWORD=Linkding@2026" `
  -e "LD_DISABLE_BACKGROUND_TASKS=True" `
  ghcr.io/sissbruecker/linkding:latest
```

- 浏览器打开 <http://localhost:9090>，用 `admin` / `Linkding@2026` 登录（仅本地练习账号）。
- 进入 **Settings → Integrations → REST API**，生成并复制 API Token。
- 如果容器已经存在，用 `docker start linkding` 启动即可。

### 2. 安装依赖

```powershell
cd C:\Users\lixin\Desktop\linkding-api-tests
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

> 如果 PowerShell 提示禁止运行脚本，先执行
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force`（只对当前窗口生效）。

### 3. 设置 Token 环境变量

不要让 Token 进入代码仓库。在启动测试的同一个 PowerShell 窗口里：

```powershell
$env:LINKING_TOKEN = Read-Host
```

粘贴 Token 回车即可。

### 4. 运行测试

```powershell
python -m pytest -v
```

预期结果：**31 passed**。

数据库断言默认读取 `C:\Users\lixin\Desktop\linkding-data\db.sqlite3`。如果数据目录在其他位置，设置：

```powershell
$env:LINKDING_DB_PATH = "你的路径\db.sqlite3"
```

### 5. 生成 Allure 报告

```powershell
python -m pytest --alluredir=allure-results --clean-alluredir
```

需要额外安装 Allure 命令行工具（2.46.2）和 JDK。当前机器的 JDK 位于 `C:\Program Files\Java\jdk-21`，Allure 解压在 `C:\Users\lixin\Desktop\tools\allure-2.46.2`：

```powershell
$env:JAVA_HOME = "C:\Program Files\Java\jdk-21"
$env:Path = "$env:JAVA_HOME\bin;C:\Users\lixin\Desktop\tools\allure-2.46.2\bin;$env:Path"
allure serve allure-results
```

## 持续集成

工作流文件：`.github/workflows/tests.yml`。在 GitHub 托管的 `ubuntu-latest` 上：

1. 用 Docker 启动 linkding 并等待健康检查通过；
2. 在容器内通过 Django shell 创建一个 CI 专用的 API Token（仅存在于本次运行）；
3. 安装 `requirements.txt` 依赖并执行 `pytest -v --alluredir=allure-results`；
4. 把 Allure 原始结果作为 artifact 上传。

触发方式：push 到 `main`、每日 UTC 00:00（北京时间 08:00）定时运行、在 Actions 页面手动触发。

## 性能基线测试

`performance/load_test.py` 是 Python 并发基准脚本（不是 JMeter），对 `GET /api/bookmarks/` 采集延迟、吞吐量和错误率。

- 单线程 100 次请求：100% 成功，平均 16.89 ms，P95 32.01 ms；
- 4–50 并发：出现 3%–9.5% 的连接级 `RemoteDisconnected` 错误；
- 经对照实验排除 Token、keep-alive 复用、IPv6 和接口逻辑；失败请求未出现在 uWSGI 应用日志中（到达应用的请求全部 200、4–12 ms），初步定位在本地 Docker Desktop 端口转发/uWSGI 接入层；
- 因此不把带错误的并发结果当作容量结论，完整数据和分析见 [performance/README.md](performance/README.md)。

## 已知限制

- 只测 REST API，不覆盖页面 UI、移动端、浏览器插件。
- 测试依赖本地运行的 linkding 实例和有效 Token；暂未并行执行。
- 测试数据以单用户为主，未覆盖多用户共享/权限隔离。
- 性能基线是单独的补充项，未包含在本套功能用例中；并发数据受本地 Docker Desktop 网络层影响，未作为容量结论。
