## Hi, 我是李炫（爱吃折耳根） 👋

**四川大学电子信息（硕士在读）**，专注于 **AI Agent 工程落地、多轮工具编排与开源社区贡献**，持续探索大模型在非标业务场景下的可靠性、安全边界与评测闭环。

---

### 技术方向与技能栈

- **AI Agent 编排与工具**：`LangGraph`（ReAct / 多节点条件路由 / `interrupt()` 人工确认与持久化检查点）、`LangChain`、Tool Calling、**MCP（FastMCP / Model Context Protocol）**、多轮上下文裁剪
- **RAG 与混合检索**：Markdown 结构分块与 SHA-256 指纹增量同步、`ChromaDB` 向量检索、`BM25 + 向量 + RRF` 混合召回、重排与多模态证据核验
- **后端与数据库**：`Python 3.11+`、`FastAPI`、`SQLAlchemy`、`Pydantic`、`MySQL 8`（读写隔离与只读边界）、`SQLGlot` AST 校验、`SSE` 流式事件推送、`JWT` 鉴权
- **前端与工程化**：`Vue 3`、`Vite`、`Element Plus`、`unittest` 单元测试、端到端 Agent 评测与 Token 成本观测、`Git / GitHub` 开源协作

---

### AI Agent 工程实践（架构与优化复盘）

> 以下两个全栈 Agent 实战项目因涉及私有业务数据与规范保护，源码托管于私有仓库；此处展示核心架构设计与个人工程优化复盘。

#### 1. 电商运营数据分析与预警 Agent
`Python` · `FastAPI` · `LangGraph` · `FastMCP` · `MySQL 8` · `Chroma` · `SQLGlot` · `Vue 3` · `SSE`

- **问题聚焦**：真实运营查数与差评排查中，大模型容易出现统计口径幻觉、越权写库、精确型号漏召回及高风险动作失控。
- **核心架构**：
  ```mermaid
  flowchart LR
      U[用户多轮提问] --> R[意图路由与范围提取]
      R -->|结构化统计| SQL[受控 NL2SQL / 参数化实付聚合<br/>MySQL只读 + SQLGlot AST校验]
      R -->|语义/晒图线索| RAG[零依赖 BM25 + Chroma 向量<br/>RRF融合 + 原图SHA-256核验]
      SQL & RAG -->|FastMCP stdio 只读隔离| EV[证据合并与去重]
      EV --> DEC[报告与风险决策]
      DEC -->|高风险写动作| HITL[interrupt 硬中断确认<br/>MySQL Checkpointer 持久化]
      HITL -->|确认通过| EXEC[事务落库 + SSE成本观测]
  ```
- **工程亮点**：
  - **受控 NL2SQL 安全边界**：单次实付统计走参数化聚合查询；自由 SQL 走 MySQL 只读账号、`SQLGlot` AST 白名单校验与 `1054` 未知列单次修复。
  - **九节点双阶段状态图 + FastMCP 隔离**：将查询分析（6 节点）与报告决策（3 节点）解耦，3 个只读查询工具通过 FastMCP stdio 子进程隔离，写操作绝不暴露给 MCP。
  - **代码级人工确认与可观测性**：高风险预警/复核动作通过 `interrupt()` 挂起并持久化至 MySQL，配套 SSE 实时节点耗时与跨进程 Token 成本采集。

#### 2. 实验室预约系统与智能预约 Agent
`Python` · `FastAPI` · `SQLAlchemy` · `LangGraph` · `LangChain` · `ChromaDB` · `MySQL 8` · `Vue 3` · `SSE`

- **问题聚焦**：打通传统业务系统从“能聊天”到“能查实时状态、能多轮澄清、能办事”的完整 Agent 闭环。
- **自主工程优化**：
  - **空闲时段校验与冲突主动推荐**：新增 `check_lab_availability` 工具实时计算实验室/设备独立空闲时段；提交预约因冲突失败时自动附带当日可用时段返回给模型，引导用户改约，替代原本“盲目提交碰壁报错”的体验。
  - **知识库结构化分块与增量同步**：重构原整篇文档静态入库逻辑，改为按 Markdown 标题层级分块（保留章节溯源）并基于文件 SHA-256 指纹自动感知新增、修改与删除。
  - **长对话控制与健壮性加固**：引入历史消息滑动窗口裁剪控制上下文开销，补齐 `Pydantic` 工具入参校验、修复设备规格字段映射 Bug，并补充内存 SQLite 回归单元测试。

---

### 开源贡献

<!-- OPEN_SOURCE_PRS_START -->
<details open>
<summary>全部已合入外部开源 PR（2）</summary>

| 仓库 | Star | PR | 合入日期 |
| :--- | :---: | :--- | :---: |
| [bytedance/deer-flow](https://github.com/bytedance/deer-flow) | ★86.8k | [#9687](https://github.com/bytedance/deer-flow/pull/9687) fix(models): validate expiresAt and Codex account_id fallback in cred... | 2026-12-24 |
| [career-ops-hq/career-ops](https://github.com/career-ops-hq/career-ops) | ★90.9k | [#9004](https://github.com/career-ops-hq/career-ops/pull/9004) refactor(providers): extract shared attrsOf helper (#8995) | 2026-12-12 |

</details>
<!-- OPEN_SOURCE_PRS_END -->

---

### 联系方式

- **城市**：成都（四川大学）
- **邮箱**：lixuanxuan124@163.com
