# knowledge-search

改这个模块时会碰到别的模块，代码里看不出的边界：

- `ks_retrieval_settings.embedding_model` 外键指向 `model_config.AIModelConfig`，删除策略是 `PROTECT`。本 App 不拥有模型配置。
- 模型配置只经 `model_config.api` 读取。不 import `model_config` 的 Model、views 或 services。
- 同一模块同时只允许一个运行中的评测批次。冲突返回 409，不并行开第二个。
- 新增检索或评测流程不再往 View 里加编排，放进 `api.py`。
