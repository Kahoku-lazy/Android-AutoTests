# AGENTS.md

## 行为规范

1. **按规模决定是否走 `OpenSpec`**：同时开发多个功能，或改动影响 **3 个及以上文件**（只数代码、配置与规格；测试与文档随改动走，不计数）时，**必须**走 `OpenSpec` 四步流程；单文件修改、同模块 ≤2 个文件的微调、纯文案 / 样式 / 文档 / 规则改动**不开变更单，直接改**。阈值与豁免见 `.agents\rules\openspec.md`（git 提交规则另见 `.agents\rules\github.md`）

2. **必须** 遵循结论先行原则，使用**麦肯锡电梯30秒理论**概括任务结果

3. **禁止带着不确定性的因素去行动**-- 发现有冲突的、有疑惑的、或者前后矛盾等问题必须要先提出来，解决后再执行；

4. **改规则必须先请示（硬约束）**-- 下列四类改动**必须先提交「变更申请」并经需求方确认，才能动代码与文档**，**不得先改后报**：
   - 修改任何 `AGENTS.md`（含各级子目录）的**红线 / 禁止事项 / 准入清单 / 依赖边界**条款；
   - **新增自定义异常类**（`engines/` 红线要求先在对应子 AGENTS 立项）；
   - 放宽或收紧**模块之间的依赖方向**（如 `engines/` 反向依赖 `apps.*`）；
   - 修改**钱与配额**相关口径（计费规则、token 统计口径、预算默认值）。

   「变更申请」至少写清四件事：**改什么、为什么必须改、影响面、怎么回退**。理由再充分也不能自己批——规则的意义就是在"看起来必须破例"时拦住 AI。

5. GitHub 版本提交前 **必须遵循** 项目制订的规则，规则文件路径 `.agents\rules\github.md`.

6. 使用`python -m` 方式运行Python文件

7. **改动前必须先评估影响面**：动手前先列出「要改哪些文件、会影响哪些入口 / 接口 / 测试」，再动代码；影响面不清、或与现有代码 / 规则冲突时，先提出再执行。最终改动的文件清单必须能对应回这份评估——多出来的文件要么补进评估，要么说明为什么多出来。

8. 提出**OCR 检查代码** 指的是使用 **Open Code Review（代码审查） 技能** 审查代码。

## 文档与工具说明

### 项目文档

1. 临时生成的代码与文件、临时生成的测试数据 **必须**放到 `temps/` 中，**禁止**在项目根目录下生成临时文件
2. agent 主动阅读的文档在 `.agents/docs/`（术语表 `glossary/`、工作流 `workflow/`）；这些文档 **必须**随代码实时维护——代码改了文档描述的事实，同一变更里同步更新
3. agent 新产出的设计文档、ARCH 文档、接口文档、评审报告默认放 `temps/`；只有需求方明确要求在 `dev_docs/` 时才放那里
4. `dev_docs/` 是需求方本地管理的开发文档目录，agent **不主动**往里新放文件；仓库只入库 `dev_docs/笔记/`，其余由 `.gitignore` 忽略
5. 架构问题 **以实际代码为准**（`backend/apps/*/api.py`、`routes.py`、`models.py`、`frontend/src/modules/*/routes.ts`），`dev_docs/` 下的 ARCH / PRD 只作参考；文档与代码不一致时以代码为准，并指出文档已过期
6. 项目全局的Python代码编写规则文档在`.agents\rules\python-code.md`
7. 全仓代码**不写注释**（模块头 / 类与函数 docstring / 行内 `#` 注释都不写）；唯一例外是交给模型的工具函数 docstring（`engines\ae_harness\tools` 下的工具）与 `tests\**\e2e` 用例 docstring，`# noqa` 等工具链指令必须保留。规则见`.agents\rules\python-docstring-style.md`
8. **大范围机械改造（一次改上百个文件）前先读**`.agents\rules\mechanical-change.md`：基线、批量进程与语义校验的做法
9. 术语统一看 [`.agents/docs/glossary/`](.agents/docs/glossary/)：平台模块是 [`platform.md`](.agents/docs/glossary/platform.md)，前端卡片是 [`frontend.md`](.agents/docs/glossary/frontend.md)，引擎能力是 [`engines.md`](.agents/docs/glossary/engines.md)


### 项目工具

1. **Python 命令一律用项目虚拟环境**：`.\.venv\Scripts\python.exe -m <模块>`（macOS/Linux：`.venv/bin/python -m <模块>`）。裸 `python` 可能指向系统解释器（本机是 3.15，缺 `django` / `MySQLdb` / `yaml` / `ruff`），会把数据库误报成 `OFFLINE`、把门禁误报成 9 项 FAIL。先自检：`.\.venv\Scripts\python.exe -c "import django, MySQLdb, yaml"` 无报错
2. 启动/停止/检查平台： `python -m run start / stop / status`（前缀同第 1 条，下同）
3. 本地质量门禁： `python -m run check`
4. 测试统一入口：`python -m pytest -c tests/pytest.ini` — **后端 / 引擎测试资产全在 `tests/` 下**（`pytest.ini` / `test_settings.py` / 用例）；前端单测另有 `frontend/tests/**/*.spec.ts`，由 `frontend/package.json` 的 `npm test`（vitest）跑，不在 `tests/` 里
