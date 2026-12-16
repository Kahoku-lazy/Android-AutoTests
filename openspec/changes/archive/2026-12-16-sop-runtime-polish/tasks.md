## 1. 装配复用

- [x] 1.1 `bound_roles.py` 增加可选 `cache`，在本次运行内复用模型客户端、工具定义与技能目录；不缓存 Agent、中间件与上下文；不传缓存时行为不变。
- [x] 1.2 `bound_sop.py` 创建运行内缓存并传给初始角色与步骤角色工厂；用真实任务对照装配耗时。

## 2. 点阵与技能

- [x] 2.1 `tools.py` 的 `marks` 改为 `[行号, 列号, nx, ny]` 四元组数组并更新工具 docstring；验证图片标注、工具 schema 与测试契约不变。
- [x] 2.2 更新 `ui-execution/SKILL.md`：紧凑 marks 读取、3×3/5×5 档位、`with_screen=true` 确认方式。

## 3. 用例数据

- [x] 3.1 通过 `case_manager.api.update_row` 将 `TC-20261117-0030` 的“新建并保存命名 DIY 灯效”拆为“打开编辑页并命名”与“保存并确认列表出现”两步，重建用例 5→6 步。

## 4. 验证

- [x] 4.1 临时脚本验证紧凑 marks、缓存复用不串上下文；运行相关 pytest、ruff、engines 风格/docstring 检查、`python -m run check`。
- [x] 4.2 发布工作流新版本后提交一次新任务（释放 4）验证新提示词/技能/拆分用例与装配耗时；若不发布则记录 release 3 限制。
