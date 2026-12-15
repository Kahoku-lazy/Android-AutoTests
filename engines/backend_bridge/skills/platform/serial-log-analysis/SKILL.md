---
name: serial-log-analysis
description: 查看与分析平台采集的串口日志：按 SKU 或端口与时间区间用正则检索命中内容、统计模板频次、排查设备行为。用户问「串口日志里有没有 X」「16:34:05~16:34:10 设备打了什么」「这段日志有什么异常」「最近设备在刷什么」时使用。
tools:
  - domain: serial_log
    preset: all
---

# 串口日志分析

## 适用场景

- 用户想知道某段时间设备打印了什么、有没有某个关键字或报错。
- 用户想按 SKU 看某个端口的日志分布，判断是不是噪声刷屏。
- 用户给了时间区间（如 `16:34:05 ~ 16:34:10` 或 `2026/11/10 ~ 2026/11/11`），要找出异常。

## 前置工具

本技能通过串口日志工具域（`serial_log`）提供两个只读工具，都只读取本地已保存的日志文件，不接触平台的采集与写入过程：

- `list_serial_logs(directory)`：查看该目录下有哪些日志文件（端口、SKU、文件数、总字节、覆盖起止时间、最近写入）。
- `search_serial_log(directory, sku, port, pattern, start, end, mode, limit, context, exclude, ignore_case, span_seconds, max_scan_lines)`：按 SKU（或端口）+ 时间区间 + 正则检索。

**日志目录固定为 `logs/serial_logs`**（相对仓库根目录的路径），两个工具都必须传 `directory="logs/serial_logs"`；目录只能是仓库 `logs/` 下的相对路径，传绝对路径、`..` 或其它目录会被拒绝（`bad_directory`）。如果当前会话没有这两个工具，直接告知用户，不要编造日志内容。

## 步骤

1. **先看范围。** 先调 `list_serial_logs(directory="logs/serial_logs")`，确认目标 SKU / 端口以及该端口的覆盖窗口（`coverage.start ~ coverage.end`），再决定怎么查。
2. **不确定区间里有什么，先用 `mode="stats"` 或 `mode="count"` 探路。** `stats` 返回按模板聚类的频次（数字、十六进制、时间戳已归一化），能一眼看出心跳类噪声；`count` 只给命中数与时间分布，不占上下文。
3. **查具体内容再上 `mode="lines"` + `pattern` 正则。** 噪声用 `exclude` 排除（例如 `ram free heap`）。命中太多时结果会标 `truncated` 并只保留最新一部分，此时加 `pattern`、缩小时间范围或提高 `limit`（上限 200）。
4. **时间写法直接用用户给的样子**：`16:34:05`（按当天）、`2026/11/10`、`2026-11-10 16:34:05`、`2026-11-10 ~ 2026-11-11`（仅日期时结束日含整天）、`-30m` / `-2h` / `-3d`（相对现在）。区间超过 1 天时 `lines` 必须给 `pattern`，否则先用 `count` / `stats`。
5. **读结论码再回答。** `ok` 有命中；`no_match` 区间有日志但没命中；`no_coverage` 区间早于保留窗口或晚于最新日志，结果带实际可用覆盖范围；`bad_time` / `bad_regex` / `bad_mode` / `unknown_sku` / `port_not_configured` / `range_too_wide` / `bad_directory` 都是可读错误，把原因告诉用户并按提示修正。

## 规则

- **只读。** 两个工具只读取本地已落盘文件，不会开关端口监听、不写库、不建连接、不改动日志文件；不要告诉用户你改了平台状态。
- **覆盖越界要如实说。** 查询区间早于保留窗口时，明确告诉用户最早只能查到 `coverage.start`，不要说成「当时没打日志」。
- **目录只传技能约定值。** 固定传 `directory="logs/serial_logs"`，不要自己构造其它路径。
- **宽区间先探路。** 超过 1 天且无明确关键字时，先用 `count` / `stats`，不要直接 `lines` 拉全文。
- **SKU 与端口至少给一个。** 不知道 SKU 时先 `list_serial_logs(directory="logs/serial_logs")` 看，不要猜。
