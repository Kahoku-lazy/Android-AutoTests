# Python 代码

- 同一业务放在同一个模块。设备工具归设备域，串口日志归 `engines/uart_log/`，不把无关业务塞进同一文件。
- 一个函数只做一件事。造模型与造智能体分开，角色定义不写进创建函数。
- 依赖只指向稳定入口。跨模块写操作走对方的 `api.py` 或门面函数，不 import 对方的内部实现。
- 改一处不应迫使无关模块一起改。需要新依赖时，先找已有入口，不平行再造一套。

注释见 [`python-docstring-style.md`](python-docstring-style.md)。`engines/` 的命名、异常与工具函数见 [`engines-code-style.md`](engines-code-style.md)。
