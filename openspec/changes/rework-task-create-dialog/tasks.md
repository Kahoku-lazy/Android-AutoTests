## 1. 勾选框

- [x] 1.1 `frontend/src/style.css`：弹窗输入外观补 `:not([type="checkbox"]):not([type="radio"])`；验证：弹窗内勾选框实测 18×18
- [x] 1.2 `CasePicker.style.css`：勾选框显式正方形（等宽高、`padding: 0`、`box-sizing: border-box`），与标题首行对齐；验证：勾选框 top 501.58px 与标题首行 top 501.58px 一致，两行标题也对齐首行

## 2. 删掉本地 YAML 来源

- [x] 2.1 `TaskCreateDialog.vue`：删来源分段、YAML 上传、里程碑面板与相关状态/函数；验证：弹窗里不再出现「本地 YAML」与「里程碑 YAML」
- [x] 2.2 `helpers/task-create.ts`：`TaskCreateInput` 去掉 `source` / `yamlName`，校验只剩用例与设备；验证：缺用例、缺设备两种文案仍出现
- [x] 2.3 `api/tasks.ts`：`runSopWorkflow` 去掉 `yaml` 入参，`case_source` 固定 `platform`；验证：真实提交请求为 `case_source=platform` + `case_ids`，无 `config`

## 3. 工作流与设备并排

- [x] 3.1 `TaskCreateDialog.vue` + `TaskCreateDialog.style.css`：顶部一行左工作流右设备，材料类工作流独占整行；验证：1440px 两个 select 同 top 268.8px、各 435px 宽；960px 掉成单列
- [x] 3.2 设备从左栏移出后，左栏只剩已选摘要；验证：宽屏仍是两栏，摘要与选择器各自完整

## 4. 回归

- [x] 4.1 `npm run test`（task-list 子集）54 passed
- [x] 4.2 `npm run typecheck`、`npm run lint:styles`、`npx eslint`、`npx prettier --check` 通过
- [x] 4.3 真实页面走查：打开弹窗、勾选用例、真实提交请求被拦截后核对载荷
