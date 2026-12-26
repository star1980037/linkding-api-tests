# 性能基线测试

用 Python 并发脚本对 linkding 的 `GET /api/bookmarks/` 做轻量性能基线测试，并记录一次连接稳定性问题的定位过程。

## 测试对象与环境

- 被测接口：`GET http://localhost:9090/api/bookmarks/`（带 Token，返回当前空书签列表）
- 被测版本：linkding v1.47.0，Docker Desktop（Windows），SQLite
- 压测客户端：Python 3.12 + requests + `ThreadPoolExecutor`
- 编写日期：2026-12-26

> 这不是 JMeter 压测，也不是完整的容量规划。数据集为空、运行时间短，结果用于建立单接口基线和练习分析指标。

## 方法

脚本：`performance/load_test.py`

- 先发 1 次预热请求确认连通；
- 每个 worker 使用自己的 `requests.Session`，顺序发 `requests-per-worker` 次请求；
- 并发度 = worker 数；
- 记录平均耗时、P50/P95/P99、最小/最大耗时、吞吐量（RPS）、错误率和错误明细；
- 一次运行的结果保存为 JSON，位于 `performance/results/`。

## 主测试结果

| 并发 | 每个 worker 请求数 | 总请求 | 成功 | 连接错误 | 错误率 | 吞吐量 RPS | 平均耗时 | P95 | P99 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 100 | 100 | 100 | 0 | 0% | 59.13 | 16.89 ms | 32.01 ms | 34.16 ms |
| 4 | 25 | 100 | 97 | 3 | 3.0% | 253.32 | 12.76 ms | 19.19 ms | 30.53 ms |
| 8 | 25 | 200 | 189 | 11 | 5.5% | 437.96 | 15.64 ms | 24.18 ms | 34.65 ms |
| 10 | 20 | 200 | 190 | 10 | 5.0% | 384.33 | 24.81 ms | 43.03 ms | 74.29 ms |
| 30 | 20 | 600 | 566 | 34 | 5.67% | 468.76 | 60.45 ms | 81.37 ms | 94.72 ms |
| 50 | 20 | 1000 | 957 | 43 | 4.3% | 425.50 | 111.09 ms | 191.06 ms | 201.70 ms |

**注意：30、50 并发的结果含大量连接错误，只能作为观察，不能当作有效容量结论。**

## 定位过程：这些错误是什么？

10 并发第一次运行时，200 个请求有 10 个失败。打开错误明细后发现不是 HTTP 状态码错误，而是连接层异常：

```text
ConnectionError: ('Connection aborted.', RemoteDisconnected('Remote end closed connection without response'))
ConnectionAbortedError(10053, '你的主机中的软件中止了一个已建立的连接。')
```

排除了几个常见嫌疑：

| 假设 | 验证 | 结果 |
|---|---|---|
| Token 或接口本身有问题 | 单线程 100 次请求 | 100/100 成功 |
| keep-alive 复用了服务端已关闭的旧连接 | 加 `--connection-close`，10 并发强制新连接 | 仍有 14/200 错误（7%） |
| IPv6 路径坏 | `LINKING_BASE_URL=http://127.0.0.1:9090`，10 并发 | 仍有 19/200 错误（9.5%） |
| 只是高并发才出现 | 4 并发出错 3/100；8 并发出错 11/200 | 并发 >1 时就会开始出现 |

**关键证据来自服务端日志（`docker logs linkding`）：**

- 日志里凡是到达 uWSGI 的请求全部是 `HTTP/1.1 200`，每个请求 4–12 ms；
- 没看到 500、worker 崩溃、harakiri 或请求超时；
- 客户端失败的连接在日志里没有对应记录，说明这些连接没有到达应用处理层；
- 日志显示只有两个 worker 进程，每个 worker 有 2 个 core（core 0/1）。

因此目前更可能的原因在**应用处理层之前**：uWSGI 的接入/监听队列，或 Windows Docker Desktop 的端口转发层在并发短连接下丢连接。仅凭现有数据不能把它定性为 linkding 的线上缺陷。

## 结论与建议

1. 单线程下接口返回正确且稳定：100/100 成功，平均 16.89 ms，P95 32.01 ms；
2. 在本地 Docker Desktop 环境下，并发 ≥4 时会出现约 3%–9.5% 的连接级失败；失败不是业务错误，也尚未到达 uWSGI 应用日志；
3. 并发度提高时延迟上升（平均 24.8 → 111.1 ms），吞吐在 30 并发后不再增长，但受错误率影响，不能据此给出精确容量；
4. 如需得到可用于生产的性能结论，应在 Linux 原生主机/容器网络下复测，并可尝试调整 uWSGI 的 worker/监听队列配置、对比不同客户端/压测工具；
5. 本次结果记录为**本地环境基线 + 一次连接层问题的定位过程**，用于说明测试分析和问题分层能力。

## 复现命令

先确认 `LINKING_TOKEN` 已设置、linkding 容器运行中，然后在项目根目录：

```powershell
python performance\load_test.py --concurrency 1 --requests-per-worker 100 --output performance\results\concurrency_1_diag.json
python performance\load_test.py --concurrency 4 --requests-per-worker 25 --output performance\results\concurrency_4.json
python performance\load_test.py --concurrency 10 --requests-per-worker 20 --output performance\results\concurrency_10_diag.json
```

定位用的命令：

```powershell
python performance\load_test.py --concurrency 10 --requests-per-worker 20 --connection-close --output performance\results\concurrency_10_close.json
$env:LINKING_BASE_URL = "http://127.0.0.1:9090"
python performance\load_test.py --concurrency 10 --requests-per-worker 20 --output performance\results\concurrency_10_ipv4.json
```
