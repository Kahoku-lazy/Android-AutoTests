# AGENTS.md

## 行为规范

1. 使用 **麦肯锡电梯30秒理论** 汇报任务结果。

2. **禁止带着不确定性的因素去行动，改动前必须先评估影响面**-- 发现有冲突的、有疑惑的、或者前后矛盾等问题必须要先提出来，解决后再执行；

3. **改规则必须先请示（硬约束）** 修改任何 `AGENTS.md`（含各级子目录）的**红线 / 禁止事项 / 准入清单 / 依赖边界** 必须申请等待决策。

4. GitHub 版本提交前 **必须遵循** 项目制订的规则，规则文件路径 `.agents\rules\github.md`.

5. 使用`python -m` 方式运行Python文件

6. 提出**OCR 检查代码** 指的是使用 **Open Code Review（代码审查） 技能** 审查代码。

## 文档与工具说明

### 项目文档

1. 临时的数据文件 **必须** 放到 `temps/` 中，**禁止** 在项目根目录下生成临时文件。

2. 项目规则文档路径: `.agents\rules`



### 项目工具

1. **Python 命令一律用项目虚拟环境**：`.\.venv\Scripts\python.exe -m <模块>`（macOS/Linux：`.venv/bin/python -m <模块>`）。裸 `python` 可能指向系统解释器（本机是 3.15，缺 `django` / `MySQLdb` / `yaml` / `ruff`），会把数据库误报成 `OFFLINE`、把门禁误报成 9 项 FAIL。先自检：`.\.venv\Scripts\python.exe -c "import django, MySQLdb, yaml"` 无报错
2. 启动/停止/检查平台： `python -m run start / stop / status`（前缀同第 1 条，下同）
3. 本地质量门禁： `python -m run check`
4. 测试统一入口：`python -m pytest -c tests/pytest.ini` — **后端 / 引擎测试资产全在 `tests/` 下**（`pytest.ini` / `test_settings.py` / 用例）；前端单测另有 `frontend/tests/**/*.spec.ts`，由 `frontend/package.json` 的 `npm test`（vitest）跑，不在 `tests/` 里
