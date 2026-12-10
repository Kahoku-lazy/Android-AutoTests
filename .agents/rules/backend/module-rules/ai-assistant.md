# ai-assistant

改这个模块时会碰到别的模块，代码里看不出的边界：

- 不依赖 `task_list`。任务创建、任务表和任务报告都不从本 App 反向引用。
- 模型配置只经 `model_config.api` 读取。不 import `model_config` 的 views 或内部实现；删除仍被名片引用的模型配置，由对方的 `PROTECT` 外键拒绝。
- 设备能力只经 `device_pool.api` 的四个回调注入。不 import `device_pool` 的 manager、pool 或锁实现。
- 文档解析用 `backend/shared/doc_text.py`。`task_list` 复用同一份实现；本 App 不 import `task_list` 的附件内部实现。
- SOP 不读 `ai_assistant_threads` 里的测试对话。改名片不改已经发送过的对话栏，只有新建的栏跟随新提示词。
- 评测只评分，不作为发布闸门。发布只校验草稿与编辑权。
- 发布版本只含编排内容（提示词、Agent 类型、工具、编排、成员、发布时显示名），**不含模型标识、模型名、厂商与服务地址**；运行时模型参数一律读 `model_config` 的当前行，改配置不需要重新发布。
