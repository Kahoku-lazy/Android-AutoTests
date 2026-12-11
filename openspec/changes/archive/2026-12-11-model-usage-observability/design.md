## Context

动机见 `proposal.md - Why`。现状：事件流已有 `ModelCallStartEvent / ModelCallEndEvent`，但事件里没有请求消息，无法判断输入模态；`UsageMonitorMiddleware` 补的正是这一块。

## Goals / Non-Goals

**Goals:**

- 每次模型调用一条记录，微秒时间，异步落库。
- 观测与计价彻底分离（不同表、不参与汇总）。

**Non-Goals:**

- 不做采样（全量）；不接 OTel；不提供查询界面（先落库，查询后续）。
- 不记录原始图片内容，只记计数。

## Decisions

### 1. 拦截点用 `on_model_call`

只有这个钩子能同时拿到 `input_kwargs["messages"]`（判模态）与返回的 `ChatUsage`（判 token）。流式必须包一层异步生成器，在 `finally` 里落库。

### 2. 引擎不写库，sink 注入

`usage_monitor.py` 暴露 `set_usage_sink()`；`backend/apps/model_observability/apps.py` 启动时把 `record_model_call` 注册进去。`create_agent` 在 sink 已注册时才挂中间件，避免无观测时增加开销。

### 3. 异步与幂等

`sink` 通过 `loop.run_in_executor` 在默认线程池执行（Django ORM 同步）；`call_id = 起始纳秒`，写库用 `get_or_create` 保证幂等。任何异常都被吞掉，不影响模型调用。

### 4. 时间精度

`occurred_at / ended_at` 用 `datetime.fromtimestamp(ns / 1e9)`（项目 `USE_TZ=False`，必须 naive 本地时间），列类型 `datetime(6)` 可存微秒。

## 模块防火墙自检

- 引擎只拿 dict 与回调，不 import `backend` / `django`。
- 新 app 只写自己的表，不修改 `usage_ledger` 与计价口径。
- 无跨 App 写操作。

## Risks / Trade-offs

- [全量写库放大写压力] → 先异步线程池；后续可改批量 flush。
- [模型未挂 `platform_ref` 时 `model_config_id` 为空] → 仍记录 provider/model，不丢数据。
- [中间件包裹流式生成器] → 必须原样透传 chunk，异常时仍落一行。

## Migration Plan

1. 迁移建表；2. 注册 app 启用 sink；3. 回滚：删除中间件挂载即可停用，表可保留。
