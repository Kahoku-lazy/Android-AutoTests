# backend/apps 索引

> **层级**：根 `AGENTS.md` → `backend/AGENTS.md` → **本文件** → `.agents/rules/backend/module-rules/`
>
> 本文件只做导航。已实现的接口、表和权限说明不在这里复述，以代码为准。

## 怎么用

1. 先读 [backend/AGENTS.md](../AGENTS.md)：分层、写库路径、响应信封、协议要点、关单清单。
2. 定位要改的模块 → 读 [`.agents/rules/backend/module-rules/`](../../.agents/rules/backend/module-rules/) 下同名文件。那里只记「改了会碰到别的模块、代码里看不出」的边界。
3. 跨模块改动 → 两个模块的 `module-rules` 都要读。依赖方向以 `backend/AGENTS.md`「分层与契约」为准。
4. 自测命令以 `backend/AGENTS.md`「关单前」为准。
