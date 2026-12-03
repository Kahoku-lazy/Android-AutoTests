# knowledge-search

改这个模块时会碰到别的模块，代码里看不出的边界：

- `ks_retrieval_settings.embedding_model` 外键指向 `model_config.AIModelConfig`，删除策略是 `PROTECT`。本 App 只读该目录，不拥有模型配置。
- 可以读 `AIModelConfig`，不 import `model_config` 的 views 或 services。
- 同一模块同时只允许一个运行中的评测批次。冲突返回 409，不并行开第二个。
- `views.py` 里已有两处跨 App 读 Model，属于待收敛的编排。新增检索或评测流程时不再往 View 里加编排，放进 `api.py`。
