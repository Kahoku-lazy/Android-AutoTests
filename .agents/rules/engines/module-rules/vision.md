# vision

改这个包时会碰到别的包，代码里看不出的边界：

- 不在引擎启动路径顶层 import 本包。cnocr 只在函数内导入，避免引擎启动就拉起重依赖。
- 不反向依赖 `backend_bridge` 或 `ae_harness`。页面文字经 `ae_harness/tools/<域>/` 接入，不在 Django View 里直接跑 OCR。
- `bounds` 与 dump 元素使用同一坐标口径。改坐标语义时，工具层与验收逻辑要一起改。
- CnOcr 只懒加载一次。不要每次 `recognize` 新建引擎，除非刻意重置并写明原因。
