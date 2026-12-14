## RENAMED Requirements

- FROM: `### Requirement: 串口日志 Tab 使用模块私有手稿 chip`
- TO: `### Requirement: 串口日志 Tab 使用模块色手稿 chip`
- FROM: `### Requirement: 端口表支持只看监听中与分页`
- TO: `### Requirement: 端口列表支持只看监听中与分页`

## MODIFIED Requirements

### Requirement: 页内以两个 Tab 承载无线端口与日志关键词

串口日志页 SHALL 提供且仅提供两个 Tab：**无线端口** 与 **日志关键词**。默认选中「无线端口」。两个 Tab 的内容 MUST 分别满足 `device-log-port-console` 与 `device-log-keyword-catalog` 的要求；切换 Tab MUST NOT 触发监听开关变更，也 MUST NOT 发出任何写请求。页面 SHALL 仅向超级管理员提供关键词新建 / 编辑 / 删除入口（口径见 `device-log-keyword-catalog`），MUST NOT 向非超管提供这些入口，也 MUST NOT 提供下载日志备份的入口。

#### Scenario: 默认打开无线端口

- **WHEN** 用户进入串口日志页
- **THEN** 默认展示「无线端口」Tab 的端口列表

#### Scenario: 切到日志关键词

- **WHEN** 用户点击「日志关键词」
- **THEN** 展示关键词表（非超管只读），端口开关状态不变

#### Scenario: 只有两个 Tab

- **WHEN** 用户查看页内 Tab 条
- **THEN** 只有「无线端口」与「日志关键词」两个 Tab，没有第三个入口

#### Scenario: 切 Tab 不发写请求

- **WHEN** 用户来回切换两个 Tab
- **THEN** 除读取端口列表 / 关键词表外不发出写请求，开关值保持不变

#### Scenario: 超管可见维护入口

- **WHEN** 超级管理员打开「日志关键词」Tab
- **THEN** 页头出现「新建关键词」按钮，行内出现编辑 / 删除操作

#### Scenario: 非超管无维护入口

- **WHEN** 普通登录用户打开「日志关键词」Tab
- **THEN** 不出现新建按钮与行内编辑 / 删除操作，表格恰为四个数据列

### Requirement: 页内权限与只读边界

串口日志页 SHALL 对已登录用户开放只读内容：端口列表、本机监听地址、当前日志文件内容与关键词对照表。监听开关与自定义端口的新增 / 编辑 / 删除 MUST 仅超级管理员可操作；非超级管理员打开页面时开关 MUST 呈现为不可操作、新增 / 编辑 / 删除入口 MUST 不可用，并给出只读说明。日志查看区 MUST 只提供刷新、调整读取行数、行内过滤、关键词高亮与复制文本，MUST NOT 提供删除、编辑、下载备份或写文件的操作。

#### Scenario: 超管可切开关

- **WHEN** 超级管理员打开无线端口 Tab 并切换某端口开关
- **THEN** 开关在二次确认后生效，页面显示该端口新的监听状态

#### Scenario: 超管可管理自定义端口

- **WHEN** 超级管理员打开无线端口 Tab
- **THEN** 可见「新增端口」入口与自定义端口行的编辑 / 删除入口，配置端口行无编辑 / 删除入口

#### Scenario: 非超管只读

- **WHEN** 普通登录用户打开串口日志页
- **THEN** 可以查看端口列表、本机监听地址、日志内容与关键词表，开关不可操作、新增 / 编辑 / 删除不可用，并显示仅超管可改

#### Scenario: 日志窗口不可写

- **WHEN** 用户在日志查看区内操作
- **THEN** 只能刷新、调整读取行数、过滤与复制文本，无法删除、编辑或下载日志文件

### Requirement: 串口日志 Tab 使用模块色手稿 chip

串口日志页的 Tab 切换 MUST 由手稿 chip 呈现（两枚：无线端口 / 日志关键词），MUST NOT 继续使用 Element Plus `el-tabs` 的默认下划线样式。未选中 MUST 为白底 + 2px 墨边 + 2px 位移硬影；选中 MUST 以模块色 `--c-workflow` 为底。该 chip MAY 由共享分段件按模块色渲染，但 MUST 与知识库页的分区 chip 几何一致；共享件 `AppTabs` 对其它模块的默认外观 SHALL NOT 因本页改变。

#### Scenario: 两枚 chip 且选中态可辨

- **WHEN** 打开 `/serial-log`
- **THEN** 卡头出现两枚 chip，默认选中「无线端口」
- **AND** 选中项底色为 `--c-workflow`，与未选中项肉眼可分，切换后下方内容随之切换

#### Scenario: 与知识库 chip 同几何

- **WHEN** 对比 `/serial-log` 与 `/knowledge-search` 的分区 chip
- **THEN** 两者的边框宽度、阴影位移与内边距一致
- **AND** 只有选中底色不同

### Requirement: 端口列表支持只看监听中与分页

端口 Tab MUST 提供「只看监听中」筛选，开启后 MUST 只保留 `enabled` 为真的端口，并 MUST 显示当前命中数与总数。左侧端口列表 MUST 分页，每页固定 **10** 行，行数取值 MUST 来自模块 `constants.ts`；分页控件 MUST 位于端口列表底部。分页与筛选 MUST NOT 触发写请求。

#### Scenario: 只看监听中

- **WHEN** 端口列表存在已停止监听的端口，用户开启「只看监听中」
- **THEN** 列表只剩监听中的端口，计数显示命中数与总数
- **AND** 关闭筛选后恢复全部端口

#### Scenario: 分页固定 10 行

- **WHEN** 端口多于 10 个
- **THEN** 端口列表按每页 10 行分页，列表底部出现「第 X / Y 页」与上一页 / 下一页
