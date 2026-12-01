## 上下文

统计接口是同步聚合，一次 10 个聚合函数、约 30 条 SQL。传输层能做的三件事：**少发**（首屏少一次请求）、**少算**（窗口内复用 + 单飞）、**少传**（304 空体）。三者互不依赖，可分别验证。

## 决策

### 1. ETag 取「内容哈希」，但排除 `last_updated`

`last_updated` 是每次聚合的当下时间，把它算进哈希会让「数据没变但重新聚合了一次」也变成新 ETag，304 永远打不中。因此：

```
etag = sha1(json.dumps(payload_without_last_updated, sort_keys=True, default=str))
```

语义变成：**304 = 数据没变**。前端收到 304 时保留原有状态（含上一次的“最近更新”时间），不再写 `ref`。

代价：数据长时间不变时，页脚时间会停在最后一次 200 的时刻。这比“每 30 秒跳一次但数据一模一样”更诚实；如果要求精确，等 Phase 1 的查询改造把 `last_updated` 换成数据侧的时间。

### 2. 缓存键是 `(user_id, is_operator)`，窗口 30 秒

统计结果与身份强相关（`cases.breakdown` 按 `created_by` 过滤、`ops` 只给运营）。键少一维就会串味。窗口取 30 秒与前端轮询对齐——这也是对 `dashboard-read-path` 里「10 秒窗口」的修正：10 秒 < 30 秒轮询，等于永远穿透。

进程内实现（`dict` + `threading.Lock`），不引入 Redis：本平台单进程部署，跨进程一致性不在本次范围。

### 3. 单飞用「每键一把锁 + 双重检查」

```
acquire(key_lock)
  if cache hit and fresh: return
  payload = build()
  store(payload)
release
```

并发未命中时只有一个线程真正 `build()`，其余在锁上等待后读到刚写的缓存。比全局锁好：不同用户不互相阻塞。

### 4. `recent_activities` 并入统计响应

首屏活动只需要 10 条，为它单开一次 HTTP 不划算，也让首屏有两套失败域。并入后：首屏 1 次请求；活动端点退化为「历史翻页专用」，参数与返回结构不变。

### 5. 304 的判定在视图层，不在中间件

只在 `DashboardStatsAPIView.get` 里比对 `If-None-Match`：这里才知道 payload 与 etag。放中间件需要二次解析响应，得不偿失。

## 风险与对策

| 风险 | 对策 |
|---|---|
| 缓存让数据“看起来不刷新” | 窗口 30 秒与轮询一致，最坏延迟一个轮询周期；`last_updated` 仍在 200 响应里 |
| 多进程部署时缓存各自为政 | 明确写进 proposal 的 non-goal；将来上多进程再换共享缓存 |
| 前端 axios 把 304 当错误 | 该请求显式 `validateStatus: s => s === 304 || (s >= 200 && s < 300)` |
| 活动并入后 stats 失败则动态也没了 | 首屏本来就是一个整体；比“KPI 有、动态没有”的半残页面更好 |

## 验证口径

- 后端：`pytest tests/dashboard/api` —— 304、窗口复用、单飞、用户隔离、`recent_activities` 字段
- 前端：`vitest tests/dashboard/p1/useDashboardStats.spec.ts` —— 304 不写 ref、不再单独请求活动端点
- 门禁：`ruff check backend/apps/dashboard`、`npm run typecheck`、`npm test`
