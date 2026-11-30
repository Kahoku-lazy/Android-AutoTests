## 目标

把「进程重启」这个事件变成可判定的事实（谁在跑、多久没心跳），而不是把它当成「所有轮次都该死」。

## 设计

### 字段

| 字段 | 类型 | 用途 |
|---|---|---|
| `owner_instance` | `CharField(max_length=64, default="")` | 执行该轮次的实例标识（进程启动时生成，如 `hostname:pid:uuid4[:6]`） |
| `heartbeat_at` | `DateTimeField(null=True, blank=True, db_index=True)` | 最近一次心跳 |

迁移只加两列 + 一个索引，不写数据回填：历史 `running` 行 `heartbeat_at` 为空，按下面的「空心跳」规则处理。

### 心跳

- 发送时（`send_message`）写入 `owner_instance` 与 `heartbeat_at`。
- 轮次线程里起一个 daemon `threading.Timer`，间隔 `HEARTBEAT_SECONDS = 15`，只在 `status == running` 时续期；结束（完成/取消/中断）即停。与 `task_runner` 的心跳同构，便于复用理解。

### 扫描

`mark_interrupted_running()` → `sweep_stale_running(now=None)`：

- 命中条件：`status == running` 且（`heartbeat_at < now - STALE_SECONDS` 或（`heartbeat_at is null` 且 `updated_at < now - STALE_SECONDS`））。
- `STALE_SECONDS = 3 × HEARTBEAT_SECONDS = 45`：给一次网络/GC 抖动留余量。
- 幂等：只改命中的行，第二次执行命中集合为空。
- 调用点：`apps.ready()`（保持不变的位置）+ 未来可挂到 `python -m run` 的清理入口。

### 为什么不用 `updated_at` 单字段

`updated_at` 既被心跳写、也被改名/取消写，语义混杂；单独心跳列才能区分「还在跑」与「只是被改过」。

### 为什么不做分布式锁

轮次是单实例内的线程，锁不解决跨实例归属；这里要的是「别误杀」，不是「互斥」。

## 风险与回退

| 风险 | 影响 | 回退 |
|---|---|---|
| 心跳到期前重启，旧轮次在 45 秒窗口内仍显示 running | 短窗口内的状态滞后，可接受 | 调小 `STALE_SECONDS` |
| 迁移新增两列 | 需 `makemigrations`；无回填 | 反向迁移即可，历史行仍可判空 |
| 多 worker 下实例标识生成 | 需确认每进程独立（用 pid + uuid） | 改用环境变量注入 |

## 验证

- 灰盒：`running` + 心跳新鲜 → 扫描不动；心跳超时 → 标中断；连续两次扫描幂等；空心跳 + `updated_at` 陈旧 → 标中断。
- 门禁：`makemigrations --check`、`python -m run check`。
- 部署演练：本机 `python -m run restart` 后，重启前的轮次在 45 秒内变为 `interrupted`。
