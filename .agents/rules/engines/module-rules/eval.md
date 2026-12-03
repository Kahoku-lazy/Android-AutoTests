# eval

改这个包时会碰到别的包，代码里看不出的边界：

- 全仓只有本包 import `deepeval`，并且必须放在函数内。`list_methods()` 不得因此触发导入。
- 不依赖 `ae_harness`。二者同级，密钥也不复用 `ae_harness` 的读取函数。
- 不认平台角色，不读业务表，不写数据库。业务合成在 `backend_bridge/eval/`，分数与理由由调用方落库。
- 判定点只写 `evaluation_steps`。不传 `criteria`，否则官方会每次重新生成步骤，分数会漂。
