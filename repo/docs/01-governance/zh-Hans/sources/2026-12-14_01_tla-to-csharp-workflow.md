# TLA+ 到 C# 开发工作流

> [中文目录](../index.md) · [原文](../../../00-human-input/2026-12-14_01_tla-to-csharp-workflow.json) · [术语表](../glossary.md) · 原始资料的简体中文译本，请以原文及原作者的表述为准。

[原始会话](https://chatgpt.com/share/6b1f7e94-ff58-83e8-b792-4b9359411f68)

## 1 · 用户 · 提问

`7b5e3696-310a-4b7a-a526-459c86504b36` · `user`

我们就如何在新时代构建端到端工作流进行了多轮讨论，该工作流始于需求分析与 TLA+ 建模，并延伸至由人工智能完成程序编写与测试。请整理并呈现你们最新、最优且经过优化的见解。我们需要明确的是：本项目的工作流程为“人类需求 + 人类提供的架构约束” -> TLA+ 建模 -> …… 最终在 C#（.NET 11）中完成工程实现，从而覆盖整个软件开发生命周期。让我们探讨该工作流应如何设计。

该软件类型主要为大型后端系统，例如 XXX 平台或类似系统——这些系统在物理上拆分为多个服务，但不同于由大量微服务堆叠而成的纯业务系统，其具备典型基础设施平台的特征。

## 2 · 助手 · 进度说明

`122509c0-99f8-5bf6-a22f-db89645e7190` · `assistant` · `commentary`

我将首先检索此前讨论过的方案，然后核实 TLA+、C# 及 .NET 11 工具的当前状态。重点将放在探讨如何在多服务基础设施平台中，从需求一路追溯至实现、测试及发布后的运行行为。

## 3 · 助手 · 进度说明

`57692d4d-6f8c-5469-89aa-78740df708b6` · `assistant` · `commentary`

我已检索到上次确定的两个关键约束：首先定义 API 背后的行为，其次为复杂组件添加协作模型；工程规范与 TLA+ 可分别维护，并通过显式映射进行关联。此次我将遵循此方向，利用调度平台中取消操作与结果提交之间的竞争条件，测试整个工作流能否检测出实现偏差。

## 4 · 助手 · 最终回答

`c703d10f-a3e2-52d2-9c2f-6390b17f9144` · `assistant` · `final`

我已重新整理了此前关于 TLA+、基于精化的实现、IronFleet、F*、PAL-CS、TlaLink、基于性质的测试、轨迹校验以及 AI 智能体的多轮讨论内容。

若今日从零开始，为这样一个长期演进的、**使用 C#/.NET 11 实现的分布式基础设施平台**设计软件开发方法论，我将采用以下方案。

核心思路仍延续此前确立的原则：

> **自上而下的语义建模与渐进式精化**
>
> 执行自上而下的语义建模，逐层细化设计，自下而上验证实现，并持续收集正确性证据。

然而，此次我将将其扩展至整个软件开发生命周期，涵盖需求分析、架构设计、实现、测试、部署、运维及持续演化，并重新划分人类与 AI 的职责边界。

我的最终目标是：

**人类决定软件应实现的功能、允许的架构以及可接受的风险；人工智能则负责完成设计、实现、验证与维护工作。机器可执行的规范用于约束人工智能。**

---

### 1. 整体架构

整体架构

```mermaid
flowchart TD
    H["Human Requirements & Architectural Constraints"]
    R["Requirements Engineering<br/>Requirements Analysis & Acceptance Criteria"]
    S["System Specification<br/>Platform External Behavioral Specification"]
    A["Architecture Design<br/>Logical Architecture & Responsibility Decomposition"]
    C["Component Specification<br/>Component Interfaces & Behavioral Contracts"]
    M["Composition Model<br/>Component Collaboration & Distributed Protocols"]
    D["Implementation Design<br/>Algorithms, Data Structures & Storage Design"]
    I["C# / .NET 11<br/>Production Implementation"]
    T["Implementation Verification<br/>Implementation Verification & Automated Testing"]
    P["Deployment Verification<br/>Deployment & Upgrade Verification"]
    O["Production Validation<br/>Continuous Production Verification"]

    H --> R --> S --> A --> C --> M --> D --> I --> T --> P --> O
    M -. "Refinement" .-> S
    D -. "Refinement" .-> C
    T -. "Conformance" .-> C
    T -. "Trace Validation" .-> M
    O -. "Actual Behavior & Counterexamples" .-> S
    O -. "Incidents & Requirements Feedback" .-> R
```

首先，这是完整的宏观视图。

- **自上而下设计**：逐步补充实现细节。
- **自底向上验证**：证明或检查较低层次是否满足较高层次的语义。
- **运行时反馈**：通过实际执行发现模型、需求及实现中的遗漏。

在整个系统中，TLA+ 是分布式行为语义的核心，但并非承担所有职责。

---

### 2. 首先阐明几项关键设计原则

#### 2.1 双层规范体系

延续前文讨论的结论，每个有意义的组件都应同时具备工程规范与行为规范。

| 维度 | 工程规范 | 行为规范 |
|---|---|---|
| 主语言 | Markdown, OpenAPI, Protobuf, C# | TLA+、逻辑谓词 |
| 关注重点 | 如何调用 | "invocation"的具体含义 |
| 数据结构 | 报文格式、数据传输对象、模式 | 抽象状态 |
| 错误 | 错误代码、异常 | 允许故障发生的条件 |
| 并发性 | 接口调用模式 | 允许的执行顺序 |
| 一致性 | 文档声明 | 可验证的行为约束 |
| 验证 | 编译器、模式及契约测试 | 模型检测与精化 |

例如，一个作业平台可提供：

```http
POST /jobs
POST /jobs/{id}:cancel
GET  /jobs/{id}
```

OpenAPI 能够很好地表达这些 API 的工程结构。

然而，以下问题需要由行为规范来回答：

- 如果“取消”与“完成”并发发生，哪一个会胜出？
- 在“取消”成功后，作业被允许继续执行多久？
- 如果客户端在请求超时后进行重试，是否会创建第二个作业？
- 如果某个工作进程在失去联系后被重新调度，当旧的工作进程恢复时，会发生什么？
- GetJob 是否允许返回过时状态？
- 已完成的作业能否重新进入运行状态？
- 调度器在重启后是否被允许丢失那些已被接受的作业？

这些正是基础设施平台最容易出错的环节。

**工程规范定义了接口；行为规范定义了该接口所承诺的世界。**

两者通过稳定的标识符、命名约定和显式映射相互关联。

我仍然不建议发明一种试图统一 OpenAPI、TLA+、C# 和测试框架的语言。

---

#### 2.2 API 背后的行为是最基本的建模单元

我认为我们上次关于此点的结论是正确的，应予保留。

首先定义组件的外部暴露行为，然后考虑该组件所需的内部协作机制。

此处的 API 含义广泛，包括：

- REST API
- gRPC
- C# 接口
- 消息订阅与发布
- 持久化存储接口
- 后台控制器所观察及修改的资源
- 操作接口
- 内部协议

对于简单组件，仅需接口和行为契约。

对于复杂组件，需添加内部组合模型。

```mermaid
flowchart TD
    A["Platform Public API"]
    B["Platform Behavioral Spec"]
    C["Platform Composition Model"]

    D["Job Management API"]
    E["Scheduler API"]
    F["Worker API"]

    G["Job Behavioral Spec"]
    H["Scheduler Behavioral Spec"]
    I["Worker Behavioral Spec"]

    J["Scheduler Composition Model"]
    K["Placement Engine"]
    L["Lease Manager"]

    A --> B --> C
    C --> D --> G
    C --> E --> H --> J
    C --> F --> I
    J --> K
    J --> L
```

由此形成递归结构。

**每个复杂组件本身均可视为一个更小的系统。**

这一过程会不断递归，直到最低层的组件足够简单，可直接由 C# 契约、标准算法验证及基于性质的测试直接处理。

---

#### 2.3 分别对逻辑组件、进程及部署单元进行建模

这是我特别建议为您所描述的基础设施平台补充的一项原则。

假设我们正在开发一个分布式计算平台。

逻辑组件可能包括：

- 作业管理器
- 调度器
- 资源管理器
- 放置引擎
- 租约管理器
- 工作进程管理器
- 工件管理器
- 协调器
- 元数据存储

然而，实际部署可能仅包含以下内容：

| 部署单元 | 包含的组件 |
|---|---|
| API 服务器 | 作业管理器、查询服务 |
| 控制平面 | 调度器、资源管理器、协调器 |
| 工作进程智能体 | 执行器、心跳、工件传输 |
| 元数据服务 | 元数据存储、事件持久化 |
| 网关 | 身份验证、路由 |

切勿强制要求每个组件都成为独立的微服务。

我会维护三种相互关联的视图：

1. **语义架构**：系统所具有的行为边界。
2. **实现架构**：代码的组织方式、依赖关系以及调用机制。
3. **部署架构**：代码运行所依赖的流程、节点以及故障域。

相同的逻辑架构既可以支持单进程开发环境，也可以适应多进程生产环境，同时还能满足未来对部署架构进行拆分调整的需求。

然而，一旦在不同流程中引入新的故障语义，就必须重新检查相关的行为模型。

---

### 3. 完整的开发生命周期

建议将开发过程划分为十个阶段。

| 阶段 | 阶段 | 主要工件 |
|---|---|---|
| L0 | 人类意图与约束 | 人工确认 |
| L1 级 | 需求规格说明书 | 一致性与完整性分析 |
| L2 级 | 系统行为规范 | TLA+ 模型检测 |
| L3 级 | 逻辑架构 | 架构约束与职责完备性 |
| L4 级 | 组件契约 | 本地行为验证 |
| L5 级 | 组成模型与协议模型 | 精化、失效建模 |
| L6 | 实现设计 | 算法与数据精化 |
| L7 | C# 实现方式 | 编译、静态分析、局部验证 |
| L8 | 实施验证 | 自动化测试与轨迹校验 |
| L9 | 部署与操作 | 部署、运行时验证以及反馈机制 |

此处，L0 至 L9 代表设计层次，而非验证强度，也不意味着必须采用瀑布式开发模式。后续每个功能特性均可独立经历完整的垂直切片流程。

---

### 4. L0–L1 阶段：人类需求分析与需求工程

#### 4.1 人类真正需要提供的内容

我认为，在人工智能时代，最重要的人工输入可归纳为五大类。

| 输入 | 示例 |
|---|---|
| 功能意图 | 用户可以提交、取消和查询计算作业。 |
| 业务语义 | 重新提交相同请求不得生成重复作业。 |
| 架构约束 | 使用 C#、.NET 11、关系型数据库及独立工作进程实现开发流程。 |
| 质量属性 | 可用性、延迟、吞吐量、恢复点目标、恢复时间目标 |
| 风险决策 | 是否允许重复执行；是否允许出现短暂的不一致情况 |

最后一项尤为重要。

例如，某人提出如下建议：

> 一个作业只能执行一次。

人工智能应主动将这一问题拆解为若干个独立的子问题：

- 作业记录是否只能创建一次？
- 在任何给定时间内，是否只能存在一个有效的执行者？
- 物理计算过程是否只能启动一次？
- 最终结果是否只能发布一次？
- 外部系统所受的副作用是否只会发生一次？
- 因重试失败而产生的计算资源成本能否被重复计算？

这些需求的实施成本与可行性存在显著差异。

现阶段，人工智能最宝贵的能力在于发现需求中隐含的分布式系统问题，并协助人类针对真正影响产品语义的决策做出选择。

---

#### 4.2 将需求转化为可追溯的规范

例如：

```yaml
id: JOB-017

title: Cancellation prevents result publication

requirement: |
  Once cancellation has been accepted,
  no execution attempt may publish a result
  for this job.

scope:
  - JobManagement
  - Worker
  - ResultPublication

assumptions:
  - Result visibility is controlled by the platform.

acceptance:
  - Cancel wins against a later commit.
  - Late worker results are rejected.
  - Retried cancellation is idempotent.
```

在这里，我要求人工智能为每一个重要需求生成以下内容：

- 正常场景。
- 边界场景。
- 禁止的行为。
- 并发场景。
- 故障场景。
- 环境假设。
- 可观测的验收标准。

尤其是**负面需求**，即系统绝对禁止执行的操作。

此后许多 TLA+ 不变量、性质测试及故障测试都可以直接由此推导出来。

---

#### 4.3 根据不同的验证系统对需求进行分类处理

这一点，我现在认为比以往任何时候都更为重要。

并非所有需求都需经过 TLA+ 流程。

| 需求类别 | 首选验证方式 |
|---|---|
| 状态转换 | TLA+ |
| 分布式一致性 | TLA+ |
| 重试与幂等性 | TLA+ 与基于模型的测试 |
| 活性与最终完成 | TLA+ 故障测试 |
| 算法正确性 | 契约、SMT、PAL-CS 与基于性质的测试 |
| 数据格式 | 模式、编译器与契约测试 |
| 架构约束 | Roslyn 分析器：架构测试 |
| 性能 | 基准测试、负载测试 |
| 容量 | 容量分析、仿真与压力测试 |
| 安全与权限 | 权限模型、策略测试与安全评审 |
| 可操作性 | 部署测试、恢复演练与运行时监控 |

最终，应建立从需求到验证方法的映射表。

每个重要需求都必须能够回答以下问题：

> 我们如何确认其已得到满足？

---

### 5. L2：系统级 TLA+ 行为建模

在此步骤中，首先应将整个系统视为黑盒。

暂时忽略内部数据库、消息队列、调度器以及工作节点的具体实现。

以计算平台为例：

```tla
VARIABLES jobs, results

Submit(j) ==
    /\ jobs[j] = "Absent"
    /\ jobs' = [jobs EXCEPT ![j] = "Queued"]
    /\ UNCHANGED results

Cancel(j) ==
    /\ jobs[j] \in {"Queued", "Running"}
    /\ jobs' = [jobs EXCEPT ![j] = "Cancelled"]
    /\ UNCHANGED results

Complete(j, r) ==
    /\ jobs[j] = "Running"
    /\ jobs' = [jobs EXCEPT ![j] = "Completed"]
    /\ results' = [results EXCEPT ![j] = r]
```

这是一个简化的行为描述片段。

系统级模型的主要职责包括：

##### 安全性

即系统永远无法进入的状态。

```tla
CancelledHasNoResult ==
    \A j \in JobIds :
        jobs[j] = "Cancelled"
            => results[j] = NoResult
```

##### 活性

在明确的环境与公平性假设下，系统最终应达成的目标。

```tla
EventuallyTerminal ==
    \A j \in JobIds :
        (jobs[j] = "Queued")
            ~> (jobs[j] \in TerminalStates)
```

##### 时间约束

例如：

- 进入“完成”状态后，系统将不再返回“运行中”状态。
- 一旦“取消”操作成功，结果便无法再被发布。
- 已被接受的作业不得无故消失。

##### 可观察语义

具体来说，需明确以下内容：

- API 返回成功的具体含义。
- “请求超时”的具体含义。
- 操作实际生效的时间点。
- 读操作被允许观察的历史状态范围。
- 并发操作被允许返回的结果集合。

对于存在超时或断开连接风险的接口，后续细化后的模型需明确区分请求发起、实际生效及响应返回三个阶段。

---

#### 我建议为该模型本身增加测试用例

此前我们主要侧重于：

> 该模型是否满足不变量？

现在我将同时关注以下几点：

> 该模型及其不变量是否真正表达了人类的需求？

因为人工智能完全有能力生成出自洽但错误的模型。

例如：

```tla
Next == FALSE
```

这种方式下，许多安全性性质（Safety Properties）能够轻易成立。

因此，该模型需要执行以下检查。

| 检查 | 用途 |
|---|---|
| 可达性 | 重要业务状态是否确实可达 |
| 动作覆盖度 | 所有重要动作是否均可执行 |
| 正面见证 | 所需场景是否具备有效的执行路径 |
| 负面见证 | 被禁止的场景是否确实已被排除 |
| 模型变异 | 在故意破坏模型后，这些性质能否检测到该问题。 |
| 假设评审 | 是否通过过于严格的环境假设规避了棘手问题 |
| 活性检查 | 是否会永久卡死 |

例如，故意取消对 `Complete` 中 “运行” 操作的检查，然后观察 `CancelledHasNoResult` 是否能够捕获到由此产生的错误。

**正式规范同样需要测试。**

一旦人工智能能够大规模生成规范，这一点尤为重要。

---

### 6. L3–L5 阶段：架构分解、组件契约与协议精化

这是整个方法论的核心部分。

#### 6.1 从外部语义推导内部架构

基于现有的系统级语义，结合人类提供的架构约束，人工智能执行组件分解。

每个组件需明确以下内容：

- 其拥有的状态。
- 其提供的外部操作。
- 它依赖于哪些组件。
- 允许发生哪些故障。
- 它承诺具备哪些性质。
- 哪些决策必须由该组件独自做出。
- 哪些信息可通过最终一致性机制进行传播。

例如：

| 组件 | 状态归属关系 | 核心职责 |
|---|---|---|
| 作业管理器 | 作业生命周期 | 作业状态转换 |
| 调度器 | 调度决策 | 调度决策 |
| 租约管理器 | 租约、代次编号 | 执行权限管理 |
| 工作进程 | 本地执行 | 作业的实际执行过程 |
| 结果管理器 | 已发布结果 | 结果可见性 |
| 协调器 | 恢复进度 | 恢复与收敛 |

在此需特别关注**状态归属关系**。

大量分布式一致性错误源于多个组件都自认为有权判定同一事实。

---

#### 6.2 每个组件都有自己的契约

例如，租约管理器：

```csharp
public interface ILeaseManager
{
    Task<Lease> AcquireAsync(
        JobId job,
        WorkerId worker,
        CancellationToken cancellationToken);

    Task<RenewResult> RenewAsync(
        LeaseToken token,
        CancellationToken cancellationToken);

    Task<ReleaseResult> ReleaseAsync(
        LeaseToken token,
        CancellationToken cancellationToken);
}
```

其对应的模型需要明确规定以下内容：

- “Acquire succeeding”的含义是什么。
- 当两个工作进程发生竞争时，允许出现哪些结果。
- Renew 能否使已过期租约复活。
- 如何处理重复的 Release 调用。
- 何时递增代次编号。
- 旧令牌是否仍有权影响资源。
- 调用方在超时后能推断出什么。

组件契约应尽可能详尽地描述所有允许的行为，为具体实现中的优化留出空间。

抽象规范中不应过早固定数据库表模式、锁定实现或调度算法。

---

#### 6.3 在组件间采用“假设 - 保证”思维模式

对于大型系统，始终展开所有组件的真实内部状态是不可能的。

组件契约需明确区分以下内容：

| 假设 | 保证 |
|---|---|
| 存储支持指定的原子条件更新操作 | 同一版本最多仅有一次更新能成功完成 |
| 调用方需提供有效的作业标识符 | 相同的请求键不会生成多个作业 |
| 依赖项最终会恢复 | 系统最终会恢复处理积压的作业 |
| 工作进程获得有效的执行权限 | 仅当前代次编号可提交结果 |

在系统组合时进行检查：

**组件 A 所依赖的假设是否确实由组件 B 或环境提供？**

此处也必须检查循环依赖。

例如，调度器假设工作节点最终会释放资源，而工作节点则假设调度器最终会通知其释放资源；两者可能陷入相互等待。

局部契约的遵守并不自动保证整体正确性。

---

#### 6.4 组合模型用于解决实际的分布式问题

接下来引入内部协作。

```mermaid
sequenceDiagram
    participant C as Client
    participant J as Job Manager
    participant S as Scheduler
    participant W as Worker
    participant D as Durable Store

    C->>J: Submit
    J->>D: Persist Job
    J-->>C: Accepted
    S->>D: Acquire Lease
    S->>W: Execute Epoch 7
    W->>W: Compute
    C->>J: Cancel
    J->>D: Commit Cancellation
    J-->>C: Cancelled
    W->>D: Publish Result Epoch 7
    D-->>W: Rejected
```

组合模型应显式涵盖以下故障类型。

- 消息丢失
- 消息重复
- 消息重排序
- 进程崩溃
- 重启
- 网络分区
- 时钟偏移
- 租约到期
- 部分故障
- 重试
- 陈旧读取
- 并发更新
- 存储故障转移
- 滚动升级

然而，默认情况下，不应在模型中显式展开所有故障。

相反，应依据组件契约与实际依赖关系，筛选出影响正确性的故障维度。

---

### 7. 精化是整个工作流的基石

这是我在工程落地中最不愿丢失的理念。

假设如下：

- `SystemSpec`：抽象平台规范。
- `ProtocolSpec`：具体分布式协议。
- `StorageSpec`，进一步涵盖了存储事务与消息持久化的相关内容。

我们需确立：

\[ StorageSpec \Rightarrow ProtocolSpec \Rightarrow SystemSpec \]

严格来说，每一层都需要对应自己的状态映射机制。

例如：

\[ ProtocolSpec \Rightarrow SystemSpec[f] \]

其中 \(f\) 将具体状态映射为抽象状态。

| 具体状态 | 抽象状态 |
|---|---|
| 作业已持久化，尚未分发。 | 处于排队等待状态 |
| 租约已分配，但工作进程尚未确认。 | 根据外部契约的不同，这些任务可能处于排队状态，也可能正在运行。 |
| 工作进程正在执行计算操作。 | 运行中 |
| 结果已生成但尚未提交 | 运行中 |
| 取消事务已提交，但工作进程仍在运行中 | 已取消 |
| 结果已正式提交 | 已完成 |

在具体的实现过程中，可能会涉及数十种内部操作。

从外部抽象行为的角度来看，其中许多都属于**不会改变抽象状态的停顿步骤**。

正是在这里，精化对于工程实现而言显得尤为重要。具体的实现方式具有很大的灵活性，同时又受到上层语义的约束。genui{"citation":{"ref":"turn460713571search12"}}

---

#### 我的最新建议：仅在重要的边界处进行精细化处理

没有必要机械性地构建十层 TLA+ 结构。

对于典型的基础设施平台而言，我认为以下三层结构已经足以满足大多数复杂功能的需求。

```mermaid
flowchart TD
    A["Abstract.Service.tla<br/>External Behavior"]
    B["Distributed.Protocol.tla<br/>Component Collaboration & Faults"]
    C["Concrete.Storage.tla<br/>Transactions, Versions & Persistence"]
    D["C# Implementation"]

    D -->|"Conformance Testing<br/>Local Proofs"| C
    C -->|"Refinement"| B
    B -->|"Refinement"| A
```

简单的组件可以跳过中间层。

尤其是那些较为复杂的共识协议、分布式事务机制以及资源归属关系规范，还可以进一步拆分细化。

对于每一次精细化操作，我要求人工智能至少提供以下内容：

1. 状态映射。
2. 初始状态对应关系。
3. 针对每项具体操作，应明确指定相应的抽象操作或停滞行为。
4. 新增的环境假设。
5. 安全性保障关系。
6. 活性与公平性是否依然成立。
7. 已完成验证工作及其相关边界范围的确认。

尤其要避免出现这样的情况：某个具体实现通过无限次内部重试来满足安全性要求，却始终无法完成对应的抽象操作。

---

### 8. L6：从协议模型过渡到实现设计

这一步骤是我们过往讨论中最大的缺失。

在完成 TLA+ 建模后，如果您直接询问 AI：

> 基于该模型实现一个 C# 服务。

很容易忽略一些关键的语义要素。

我现在更倾向于在两者之间添加一份明确的**实现设计规范**。

其中应包含以下内容：

| 设计内容 | 需要解答的问题 |
|---|---|
| 表示方法 | 抽象状态是如何通过具体数据来表现的 |
| 原子性 | 哪些操作必须以原子性方式完成？ |
| 线性化点 | 操作在确切的哪个时刻开始生效 |
| 持久性 | 哪些状态必须被保留下来？ |
| 并发性 | 多个调用如何协同工作 |
| 恢复 | 系统崩溃后的恢复机制 |
| 错误映射 | 低级错误如何映射到外部语义 |
| 副作用 | 外部副作用的提交与去重 |
| 可观测性 | 如何观测真实的状态转换 |

例如，结果提交。

##### 抽象语义

```tla
Complete(j, r)
```

##### 具体设计

```sql
UPDATE Jobs
SET Status = 'Completed',
    ResultId = @resultId,
    Version = Version + 1
WHERE JobId = @jobId
  AND Status = 'Running'
  AND Epoch = @epoch;
```

##### 映射

| TLA+ | 实现 |
|---|---|
| `jobs[j]` | `Jobs.Status` |
| `currentEpoch[j]` | `Jobs.Epoch` |
| `results[j]` | `Jobs.ResultId` |
| `Complete` | 事务中的条件更新操作 |
| 操作开始生效 | 提交操作成功 |
| 守卫条件不满足 | 更新后的行数为 0。 |

此时已经可以非常清楚地验证，由人工智能生成的代码是否符合原始设计要求。

还有另一个关键细节需要注意。

如果结果先被写入 Blob Storage，然后再更新数据库，那么：

- Blob 上传本身可视为一个内部停顿步骤。
- 数据库事务的提交决定了结果何时才能正式被看到。
- 未提交的 Blob 是等待垃圾回收的对象。
- 外部读取无法绕过结果发布记录。
- 若 Blob 在数据库提交前即可被用户观测，则上述精化映射可能不再成立。

**真正需要精心设计的是那些跨越抽象模型与外部副作用之间的边界。**

---

### 9. L7：优化 C# 架构以适应验证需求

我会主动推动生产系统采用更易于建模、测试与验证的实现架构。

#### 9.1 功能核心与命令式外壳

尽可能从输入/输出操作中提取决策逻辑。

例如：

```csharp
public static Decision Decide(
    JobState state,
    JobCommand command,
    DateTimeOffset now)
{
    return command switch
    {
        CancelJob => DecideCancellation(state),
        CompleteJob completed =>
            DecideCompletion(state, completed),
        StartJob start =>
            DecideStart(state, start, now),
        _ => Decision.Reject("Unknown command")
    };
}
```

决策可以包含以下内容：

```csharp
public sealed record Decision(
    JobState NextState,
    ImmutableArray<Effect> Effects,
    CommandResult Result);
```

执行层负责以下职责：

```csharp
var state = await repository.LoadAsync(id, ct);

var decision = JobMachine.Decide(
    state,
    command,
    clock.GetUtcNow());

await repository.TryCommitAsync(
    state.Version,
    decision,
    ct);
```

实际实现仍需处理冲突、重试、幂等性、事务提交结果的不确定性等问题。

这种设计所带来的好处包括：

- 状态被显式化。
- 决策逻辑可以独立进行测试。
- 便于开展基于性质的测试。
- 便于开展模型差分测试。
- 本地算法可以被正式证明其正确性。
- 便于注入时间与随机输入。
- 当 AI 修改局部逻辑时，更易控制其影响范围。

重要的是，最终提交在存储层仍需并发控制以保证正确性。纯函数本身无法解决分布式竞态问题。

---

#### 9.2 显式化非确定性

平台核心逻辑应避免直接依赖以下内容：

```csharp
DateTime.UtcNow
Guid.NewGuid()
Random.Shared
Task.Delay(...)
```

使用可替换的时间源、随机源、ID 生成器及调度机制。

.NET 内置的 `TimeProvider` 配合 `FakeTimeProvider` 已能很好地处理时间相关的确定性测试。

这直接服务于后续的确定性仿真测试。

---

#### 9.3 将架构约束转化为可执行规则

例如：

- 领域项目不得依赖数据库驱动程序。
- 调度算法不得直接调用网络。
- 禁止绕过仓库修改受保护状态。
- 关键路径必须使用指定的时间源。
- 所有作业的状态转换必须通过指定的入口点。
- 任何特定的外部副作用都必须通过提交机制。

可通过以下方式进行检查：

- Roslyn 分析器
- 可空引用类型
- 架构依赖测试
- 源代码生成器
- 将编译器警告视为错误
- CI 静态分析

应尽可能将人为定义的架构约束转化为机器可验证的规则。

否则，在经过数百轮长期的人工智能维护后，若仍依赖 AGENTS.md 中的文本约定，将难以保证架构不会发生漂移。

---

### 10. TLALink、PAL-CS、F*与 Z3 的应用场景

经过这几轮讨论，我目前的工具选择集已较为明确。

| 工具 | 定位策略 | 在系统中的重要性 |
|---|---|---|
| TLA+ | 分布式行为规范 | 核心部分 |
| TLC | 有限状态模型检测 | 核心部分 |
| TLAPS | 高风险模型的演绎证明 | 按需提供 |
| Apalache | 符号化有界模型检测 | 互补的 |
| TlaLink | 模型、源代码与验证证据的关联 | 优先采用 |
| PAL-CS | 本地 C# 实现的演绎证明 | 逐步引入 |
| F* / Pulse | 深度算法与实现验证 | 特殊场景 |
| Z3 | SMT 求解、性质验证与反例构造 | 基础能力 |
| Dafny | 独立的高价值算法验证 | 可选项 |
| Roslyn | C# 语义分析与架构规则 | 核心部分 |

#### 10.1 TlaLink 的重要性已超出我们最初讨论时的预期

我再次仔细审视了当前的 [Microsoft TlaLink](https://github.com/microsoft/tlalink)。

如今，它已与我们设定的目标高度契合，具体包括以下几点：

- 使用 Roslyn ID 定位 C# 声明。
- 检查形式化模型与源代码之间的关联关系。
- 检查某些源代码结构约束。
- 在支持的场景中，对带有测量工具的执行程序进行模型验证。
- 跟踪由于代码、模型及工具版本变更所导致的验证证据失效情况。
- 支持 TLA+、PlusCal、P 以及 Dafny 等正式化资产。

这意味着我们之前设想的规范集成框架中的部分内容可以直接被重新利用。

我现在优先考虑在现有基础上进行扩展，而不是从头开始构建一个完整的代码到模型之间的映射系统。

然而，它仍然无法自动证明任意一个 C# 程序确实实现了其对应的 TLA+ 规范。

---

#### 10.2 PAL-CS 负责处理高价值实施证明中的最后环节

我对 PAL-CS 仍持乐观态度。

它特别适用于以下场景：

- 状态转换函数。
- 资源分配算法。
- 配额计算。
- 区间与集合操作。
- 调度优先级计算。
- 数据结构不变量。
- 代次编号与版本检查。
- 序列化中的边界算法。

然而，最新的官方 PAL-CS 文档仍明确将其定位为实验性工具；其验证结果仅适用于生成的 Pulse 契约及其依赖假设，目前尚未建立所有受支持 C# 程序的语义保持证明。

因此，我不会让整个生产项目依赖 PAL-CS 进行构建。

我将把证明工作集中在 C# 中一个经过精心设计、依赖较少且可独立验证的子集上。

---

#### 10.3 真正尚未得到完全解决的问题

理想情况下，我们希望实现以下几点：

\[ CSharpImplementation \Rightarrow ConcreteTLA \Rightarrow AbstractTLA \Rightarrow Requirements \]

目前，最困难的部分依然存在：

\[ CSharpImplementation \Rightarrow ConcreteTLA \]

尤其是涉及以下方面：

- CLR 执行语义。
- async/await.
- 事务隔离性。
- 例外情况。
- 真实的输入/输出操作。
- 外部服务。
- 系统崩溃。
- 数据库驱动程序。
- 网络重试。

我的工程处理方式是：

**验证那些能够被证明的部分，通过多种独立的验证机制不断缩小剩余部分的正确性差距，并明确标示出哪些内容仍属于可信假设。**

切勿让整个软件工程工作陷入等待一个尚未成熟的多用途端到端验证工具链的困境中。

---

### 11. L8：为人工智能时代重新设计测试系统

我认为这部分才是最值得投入工程资源的。

在传统的"AI 编写代码”以及“基于代码生成单元测试”的模式下，很容易生成出逻辑自洽但完全误解需求的实现与测试套件。

因此，我将建立多个独立的测试来源。

```mermaid
flowchart TD
    R["Human Requirements"]
    S["TLA+ Specification"]
    C["Component Contracts"]
    I["C# Implementation"]

    R --> A["Acceptance Tests"]
    S --> B["Model-Based Tests"]
    S --> D["Trace Validator"]
    C --> E["Property-Based Tests"]
    C --> F["Reference Oracle"]
    I --> G["Unit Tests"]
    I --> H["Mutation Testing"]

    A --> V["Verification"]
    B --> V
    D --> V
    E --> V
    F --> V
    G --> V
    H --> V
```

#### 11.1 完整测试矩阵

| 测试类型 | 检测到的主要问题 | 推荐使用的工具或方法 |
|---|---|---|
| 单元测试 | 本地实现错误 | MSTest |
| 契约测试 | 契约违约行为 | 模式、契约测试 |
| 基于性质的测试 | 边界条件与输入组合 | CsCheck, FsCheck |
| 状态测试 | 多步状态转换错误 | CsCheck：自定义状态机 |
| 基于模型的测试 | 实现与模型存在偏差 | TLC：测试适配层 |
| 差异测试 | 算法结果错误 | 参考判定器 |
| 变形测试 | 缺乏确切预期值的算法 | 性质关系 |
| 变异测试 | 缺乏故障检测能力的测试 | Stryker.NET |
| 并发测试 | 线程竞争与异步竞态条件 | Coyote：受控调度机制 |
| 仿真测试 | 分布式故障组合 | 自定义确定性仿真 |
| 轨迹校验 | 实际执行结果与规范要求不符 | TlaLink, TLC |
| 集成测试 | 实际依赖关系中的行为差异 | 测试容器等工具。 |
| 性能测试 | 性能退化现象 | BenchmarkDotNet：负载测试工具 |
| 韧性测试 | 故障恢复问题 | 故障注入 |
| 升级测试 | 旧版本与新版本之间的不兼容性问题 | 多版本集群测试 |

对于 .NET 11 项目，建议优先采用 Microsoft.Testing.Platform 作为统一的测试执行入口，并将 MSTest 作为标准测试框架。CsCheck 与 Stryker.NET 等工具则分别承担各自的验证职责。在项目启动阶段，需锁定具体版本并进行兼容性验证。

其中四项能力，我认为在基础设施平台建设中应优先考虑。

---

### 12. 四种最重要的高级测试能力

#### 12.1 基于模型的测试

根据 TLA+ 的状态图或模型执行结果生成测试用例，以此指导实际的 C# 实现过程。

例如，TLC 找到了一条有效的执行路径：

```text
Submit
AcquireLease
Start
ExpireLease
AcquireLease
Cancel
RejectOldResult
Restart
Query
```

通过适配层转换为：

```csharp
await platform.SubmitAsync(job);
await scheduler.AcquireAsync(job, worker1);
await worker1.StartAsync(job);

clock.Advance(leaseDuration);

await scheduler.AcquireAsync(job, worker2);
await platform.CancelAsync(job);

await worker1.TryPublishAsync(result);

await cluster.RestartAsync();

var actual = await platform.GetAsync(job);
```

然后检查实际状态是否满足该模型所允许的行为。

在这一方向上，针对分布式系统的模型检测引导测试已经具备了丰富的研究基础与实践成果，例如 Mocket 项目。genui{"citation":{"ref":"turn635179887search16"}}

有两点需要注意：

- 抽象操作并不一定对应于可直接调用的生产环境 API。
- 非确定性模型不应要求实现过程必须选择某一条唯一有效的路径。

因此，需要一个适配层来将可控输入、内部调度过程以及可观察的结果区分开来。

---

#### 12.2 判定器测试

对于采用复杂算法的基础设施平台，该方法非常值得使用。

假设调度器实现了高度优化的资源分配算法。

生产环境实施方案：

- 优先队列。
- 索引表。
- 增量更新。
- 并发性。
- 缓存。

参考判定器可采用以下方式：

- 全量扫描。
- 枚举。
- 简单集合操作。
- 小规模约束求解。
- Z3.

例如：

```csharp
var actual = optimizedScheduler.Place(request, cluster);
var expected = referenceScheduler.Place(request, cluster);

AssertEquivalent(actual, expected);
```

如果存在多个正确答案，请进行检查：

```csharp
AssertFeasible(actual);
AssertRespectsQuota(actual);
AssertNoCapacityViolation(actual);
```

只有当需求真正承诺了最优性时，才应将其与最优解进行对比。

**在人工智能时代，一个极其重要的变化在于：我们现在有能力承担为同一复杂算法长期维护两种不同实现方案的成本。**

一方追求简洁性、清晰性和易于验证。

另一方追求生产性能。

两者应尽可能独立设计，避免共享相同的有缺陷的算法核心。

---

#### 12.3 轨迹校验

这是 TLA+ 与实际生产代码之间非常重要的桥梁。

基于模型的测试的方向是：

\[ Model \rightarrow Implementation \]

轨迹校验的方向是：

\[ Implementation \rightarrow Model \]

例如，实际系统会产生如下结果：

```json
{
  "action": "CommitResult",
  "jobId": "J42",
  "epoch": 7,
  "previousVersion": 12,
  "version": 13,
  "result": "Accepted"
}
```

将实际执行轨迹映射到模型的状态与操作，并检查是否存在针对该执行轨迹的有效模型解释。

相关研究已展示了如何利用 TLA+ 验证分布式程序的实际执行轨迹。

对于分布式平台，必须记录以下内容：

- 操作 ID
- 实体 ID
- 请求 ID
- 代次编号
- 版本
- 因果关系
- 提交结果
- 逻辑状态转换
- 模型/构建版本

禁止仅依据不同机器上的墙钟时间戳对数据进行排序。

尝试利用事务版本、因果关系以及操作调用间隔来重构有效的偏序执行轨迹。

此外，轨迹校验还应能够区分以下情况：

- 有效
- 无效
- 无法得出明确结论

若关键日志缺失且无法判定，应返回“结论不明确”。

有限的执行轨迹亦无法直接证明所有后续执行均满足活性要求。

---

#### 12.4 确定性仿真测试

**若仅能在大规模基础设施平台中除 TLA+ 外再投资一项高级基础设施技术，我会选择此项。**

我们需要能够在单个进程中运行多个真实的 C# 组件实例，并对其进行控制：

- 时间。
- 网络。
- 磁盘行为。
- 消息交付。
- 故障。
- 重新启动。
- 随机数。
- 顺序安排。

```mermaid
flowchart TD
    S["Deterministic Simulator"]
    T["Virtual Clock"]
    N["Virtual Network"]
    D["Simulated Storage"]
    F["Fault Injector"]
    Q["Controlled Scheduler"]

    S --> T
    S --> N
    S --> D
    S --> F
    S --> Q

    Q --> A["API Server"]
    Q --> B["Control Plane"]
    Q --> C["Worker 1"]
    Q --> E["Worker 2"]

    A --> V["Trace Validator"]
    B --> V
    C --> V
    E --> V
```

例如：

```csharp
await simulation.RunAsync(
    seed: 481516,
    scenario: async cluster =>
    {
        await cluster.SubmitAsync(job);

        cluster.Network.Partition(worker1);

        cluster.Clock.Advance(
            TimeSpan.FromMinutes(5));

        cluster.Crash(scheduler);

        cluster.Restart(scheduler);

        cluster.Network.Heal();

        await cluster.RunUntilQuiescentAsync();
    });
```

理想情况下，任何故障都应能够通过以下方式被精确重现：

```text
Seed + Scenario + Schedule + Build
```

在初期阶段，无需开发功能完备的、类似 FoundationDB 风格的模拟器。

你可以按顺序逐步添加这些组件：

1. 可控时间。
2. 可控网络。
3. 可控故障。
4. 可控持久性。
5. 可控调度。
6. 自动反例缩减。
7. 与 TLA+ 轨迹校验器的集成。

Coyote 可以作为某些并发调度测试的候选平台，但我不会基于“它必须与所有 .NET 11 应用程序代码兼容”这一假设来构建完整的平台仿真功能。

---

### 13. 规范集成框架的设计方式

经过重新考虑，我认为这一框架应当成为整个人工智能开发系统的公共基础设施。

然而，它应当保持轻量级。

其核心在于管理不同规范、实现方案与证据之间的关联关系。

#### 13.1 统一语义标识符

例如：

```yaml
id: JOB-CANCEL-001

requirements:
  - JOB-017

interface:
  operationId: CancelJob

model:
  module: JobLifecycle
  action: Cancel

properties:
  - CancelledHasNoResult
  - TerminalStateMonotonic

implementation:
  symbol: JobService.CancelAsync

verification:
  - JobCancellationProperties
  - ConcurrentCancelAndComplete
  - CancelTraceValidation
```

这是一种建议采用的项目级描述格式，可由部分手写配置信息与自动发现的结果组合而成。

TlaLink 已能维护的源代码映射关系及验证证据，无需在此处重复录入。

#### 13.2 最终会形成关系图结构

```mermaid
flowchart TD
    R["Requirement JOB-017"]
    A["API CancelJob"]
    S["TLA+ Cancel"]
    P["Invariant"]
    C["C# CancelAsync"]
    D["Storage Transaction"]
    T["Tests"]
    V["Trace Validation"]
    E["Verification Evidence"]

    R --> A
    R --> P
    A --> S
    S --> P
    S --> C
    C --> D
    P --> T
    C --> T
    S --> V
    C --> V
    T --> E
    V --> E
```

该关系图能够解答许多以往需要人工处理的疑问。

- 哪段代码实现了该需求？
- 哪些行为规范会因该方法的变化而受到影响？
- 哪些 TLA+ 操作没有对应的实现？
- 哪些 API 没有行为契约？
- 哪些性质完全没有测试用例？
- 哪些验证证据已失效？
- 更改数据库隔离级别会影响哪些协议假设？
- 哪些生产事件没有对应的回归测试？

#### 13.3 我不会优先开发统一的规范 DSL

我会优先开发以下四项功能：

| 能力 | 角色 |
|---|---|
| 发现 | 自动发现 API、模型、源代码及测试用例 |
| 映射关系 | 保持跨语言语义对应关系 |
| 影响分析 | 计算变更的影响范围 |
| 证据管理 | 管理验证结果及失效条件 |

测试用例生成、反例转换以及智能体接口可后续添加。

该框架甚至不一定需要独立的数据库。首个版本可完全依赖仓库中的声明性文件、Roslyn 分析结果以及 CI 生成的 JSON 索引表。

---

### 14. AI 智能体如何分工协作

我不建议采用让一组智能体自由讨论后再投票判定正确性的方式。

此处更合适的做法是明确职责划分、使用独立工件，并通过机器进行验证。

| 智能体角色 | 职责 | 主要输入 | 主要输出 |
|---|---|---|---|
| 需求智能体 | 消除歧义，发现遗漏 | 人工需求 | 需求 |
| 架构智能体 | 系统分解 | 需求与架构约束 | 架构、ADR 规范 |
| 规范智能体 | 行为建模 | 需求、接口 | TLA+ |
| 验证智能体 | 寻找反例，验证精化 | 规格说明 | 性质与证明 |
| 实现智能体 | 生产环境实现 | 已确认设计 | C# |
| 测试智能体 | 独立生成测试用例 | 需求与规格说明 | 测试用例与判定器 |
| 合规审查员 | 检查规格偏差 | 规格、代码与证据 | 研究结果 |
| 可靠性智能体 | 部署、恢复与故障测试 | 系统架构 | 部署与仿真 |
| 维护智能体 | 分析生产事故原因 | 追溯事件 | 回归测试场景及修复措施 |

这些属于逻辑角色划分，无需同时运行九个模型实例。

简单任务可由同一模型在多个阶段中完全处理。

在以下环节必须保持关键模块的独立性：

##### 1. 与实现无关的测试设计

测试智能体首先读取需求与规格说明，生成验收标准、性质及判定器。

尽可能在看到具体的开发实现之前完成核心测试设计。

##### 2. 实现过程不得擅自降低规范要求

如果智能体发现某项规范难以实现，应提交以下内容：

- 具体的矛盾。
- 反例。
- 性能成本或架构成本。
- 其他提议。

它绝不能为了使测试通过而悄悄修改不变量。

##### 3. 评审智能体应直接检查语义内容

例如：

> JOB-017 要求在取消操作成功后不得发布任何结果。当前的实现方式是先发送取消成功的响应，然后再异步地确认取消状态；存在某种执行路径，使得旧的工工作进程在响应返回之后仍成功提交结果。

这种评审的价值远高于普通的代码风格检查。

##### 4. 机器验证结果具有优先性

- 编译器检测到类型错误。
- TLC 发现反例。
- 判定器发现结果不一致。
- 仿真发现可重现的故障。
- SMT 求解器发现违反契约的输入。

上述结果不能通过智能体间的共识被覆盖。

---

### 15. 整体 CI/CD 应如何设计

我将采用分层验证，以避免在每次提交时运行所有模型及大规模故障模拟。

| 阶段 | 执行内容 | 建议的初始预算 |
|---|---|---:|
| 本地 | 编译、分析器与本地单元测试 | 30 秒 |
| 提交前操作 | 映射、格式化以及快速性质测试 | 1 到 2 分钟 |
| 拉取请求 | 受影响的模型、契约、集成方案及有界仿真 | 5 至 15 分钟 |
| 合并 | 组件间测试、回归反例、真实存储环境 | 15 至 30 分钟 |
| 夜间 | 大型模型、变异机制与大规模随机模拟 | 1 到 6 小时 |
| 每周 | 深部故障探测、产能评估及长时间运行测试 | 数小时至一天 |
| 发布 | 升级、回滚、恢复及性能基线 | 根据发布规模来划分 |
| 生产环境 | 不变量监视器与采样轨迹校验 | 连续的 |

上述时间均为工程目标，可根据实际成本进行调整。

最重要的是，依据上述映射关系，计算受影响的验证作用域。

例如：

修改放置算法：

- 重新运行算法性质测试。
- 重新运行参考判定器。
- 重新运行资源分配模型。
- 重新运行性能测试。
- 重新运行调度相关模拟。

修改租约到期语义：

- 重新运行租约模型。
- 重新运行调度器组合模型。
- 重新运行工作进程重连测试。
- 重新运行取消与结果提交竞态测试。
- 重新运行故障模拟。
- 验证与旧版本工作进程的兼容性。

当影响分析无法确定作用域时，应扩大验证范围。

---

### 16. 验证强度需明确分级

此处建议沿用前文提及的 L0–L5 分级思路，但将其更名为 V0–V5，以避免与生命周期层级产生混淆。

| 等级 | 验证强度 | 直接证据 |
|---|---|---|
| V0 版本 | 文档编写规范 | 评审 |
| V1 版本 | 结构验证 | 编译、模式、分析器 |
| V2 版本 | 行为测试 | 单元测试、集成测试与验收测试 |
| V3 版本 | 系统化测试 | PBT、判定器、仿真技术 |
| V4 版本 | 形式化模型与实现符合性检查 | 模型检测、精化、轨迹校验 |
| V5 版本 | 演绎证明 | 使用 TLAPS、PAL-CS、F* 等工具进行范围限定验证 |

对于整个基础设施平台，可采用如下默认策略：

| 模块 | 推荐目标 |
|---|---|
| 数据传输对象、配置解析 | V1–V2 |
| 普通 CRUD 操作 | V2 版本 |
| API 幂等性 | V3 至 V4 版本 |
| 缓存一致性 | V3 至 V4 版本 |
| 调度算法 | V3：关键算法；V5：高级算法 |
| 资源配额 | V4：关键计算流程；V5：高级分析模块 |
| 租约、代次编号与围栏机制 | V4 至 V5 版本 |
| 分布式状态机 | V4 版本 |
| 故障恢复协议 | V4 版本 |
| 核心共识协议 | V4 至 V5 |

此处的层级属于管理目标；性质不同的证据不能简单地视为可相互替代。

例如，即使某个状态转换函数获得了 V5 级别的验证证明，它仍然无法替代涉及数据库和网络环境的集成测试。

最终报告还应当具体记录以下内容：

- 已证明的性质。
- 经过有界模型检验的模型。
- 经过测试的执行轨迹。
- 仍作为假设处理的依赖关系。

---

### 17. L9：部署、生产环境与长期演进

我发现，许多采用形式化方法的软件开发提案在代码实现和测试完成后便戛然而止。

对于基础设施平台而言，这尚不足够。

#### 17.1 部署本身也是一种分布式协议

在生产环境中，以下各项可能同时共存：

```text
Control Plane V2
Worker V1
Worker V2
Database Schema V2
Persisted Messages V1
```

因此，必须考虑以下几点：

- 旧协议与新协议的兼容性。
- 旧版与新版数据库模式。
- 旧版本消息的重放。
- 现有租约。
- 部分升级。
- 部分回滚。
- 中断的数据迁移。
- 功能标志的组合。
- 旧配置与新配置的共存。

对于关键协议，滚动升级应直接纳入 TLA+ 模型。

例如，允许：

```tla
UpgradeNode(n)
DowngradeNode(n)
MigrateRecord(j)
ReplayOldMessage(m)
```

随后重新验证原有的关键不变量。

---

#### 17.2 生产环境中的持续验证

并非所有 TLA+ 性质都适合在线检查。

我会将其分为以下几类：

| 类型 | 检查方法 |
|---|---|
| 单状态转换 | 运行时断言 |
| 数据库局部不变量 | 约束与条件更新 |
| 跨记录一致性 | 后台扫描 |
| 跨服务行为 | 轨迹校验 |
| 最终完成需求 | 进度监控、SLO |
| 故障恢复能力 | 定期演练 |

例如：

- 已取消的作业不得生成结果。
- 同一资源不得存在多个有效的责任主体。
- 分配的资源不得超过约定的容量上限。
- 作业不得在没有正当理由的情况下长时间处于中间状态。

耗时较高的检查可以离线执行。

对于涉及安全的关键局部约束，应尽可能在提交路径上直接阻止任何非法状态。

---

#### 17.3 事件必须反馈至规范系统

任何真实缺陷都应使系统难以重复同类错误。

```mermaid
flowchart TD
    A["Production Incident"]
    B["Extract Execution Trace"]
    C["Shrink to Minimal Counterexample"]
    D{"Does Existing Spec Prohibit This Behavior"}
    E["Supplement Requirements or Fix Spec"]
    F["Locate Deviation Between Implementation and Spec"]
    G["Add Regression Tests & Simulation Scenarios"]
    H["Fix Implementation & Re-verify"]
    I["Update Verification Evidence"]

    A --> B --> C --> D
    D -->|"No"| E
    D -->|"Yes"| F
    E --> G
    F --> G
    G --> H --> I
```

例如，有用户报告作业重复执行。

人工智能首先需确定：

1. 需求是否禁止重复的物理执行？
2. 模型是否体现了该需求？
3. 该模型是否遗漏了工作进程恢复方案？
4. 实现过程是否跳过了代次编号检查？
5. 存储行为是否违反了模型假设？
6. 为什么现有的测试未能发现这个问题？
7. 我们该如何为这一执行过程建立永久性的回归测试机制呢？

从长远来看，这些生产环境中的反例将成为整个工程努力中极具价值的资产。

---

### 18. 推荐的仓库结构

我会优先采用单仓库模式，以统一管理平台语义、工程实现及验证证据。

```text
Platform/
├── AGENTS.md
├── Platform.slnx
├── Directory.Build.props
├── Directory.Packages.props
│
├── requirements/
│   ├── functional/
│   ├── quality/
│   ├── constraints/
│   └── acceptance/
│
├── architecture/
│   ├── decisions/
│   ├── logical/
│   ├── deployment/
│   ├── failure-model/
│   └── assumptions/
│
├── contracts/
│   ├── openapi/
│   ├── protobuf/
│   └── events/
│
├── specs/
│   ├── system/
│   ├── protocols/
│   ├── components/
│   │   ├── JobManagement/
│   │   ├── Scheduling/
│   │   └── Leases/
│   ├── refinement/
│   └── properties/
│
├── src/
│   ├── Platform.Domain/
│   ├── Platform.Scheduling/
│   ├── Platform.Leases/
│   ├── Platform.Persistence/
│   ├── Platform.ApiServer/
│   ├── Platform.ControlPlane/
│   └── Platform.Worker/
│
├── verification/
│   ├── mappings/
│   ├── proofs/
│   ├── oracles/
│   ├── adapters/
│   ├── trace-validation/
│   └── counterexamples/
│
├── tests/
│   ├── Unit/
│   ├── Properties/
│   ├── Contracts/
│   ├── ModelBased/
│   ├── Integration/
│   ├── Simulation/
│   ├── Upgrade/
│   └── Performance/
│
├── tools/
│   ├── SpecIntegration/
│   ├── Analyzers/
│   ├── Simulator/
│   └── VerificationCli/
│
├── deploy/
│   ├── infrastructure/
│   ├── migrations/
│   └── manifests/
│
└── operations/
    ├── dashboards/
    ├── alerts/
    ├── runbooks/
    └── incidents/
```

对于大型项目，将组件的模型、测试及实现代码置于组件目录附近，可降低 AI 获取上下文的成本。

完整的验证报告、大量仿真日志及临时生成的状态图应存入 CI 制品中，而仓库则用于保存可复现的输入、长期反例及必要基线。

---

### 19. 在未来新增功能时，人工智能的实际运作机制是怎样的

假设有人提出了一项需求：

> 支持作业抢占。高优先级作业可抢占低优先级作业，且低优先级作业允许稍后重新调度。

人工智能应自主完成以下工作流。

| 步骤 | 具体工作 |
|---|---|
| 1 | 搜索现有的作业、调度、资源及租约规范 |
| 2 | 识别与现有需求的冲突 |
| 3 | 明确抢占机制是否会导致进度丢失或重复执行 |
| 4 | 修改外部作业行为规范 |
| 5 | 添加 Preempt 动作及相关性质 |
| 6 | 检查作业状态机及资源容量的不变量 |
| 7 | 修改调度器、工作节点及租约契约 |
| 8 | 建模抢占与完成、取消、崩溃之间的竞态条件 |
| 9 | 验证协议精细化关系 |
| 10 | 设计代次编号、持久化机制与恢复流程 |
| 11 | 独立生成验收测试、性质测试及判定器。 |
| 12 | 生成可运行的 C# 代码 |
| 13 | 运行模型测试和真实数据库测试 |
| 14 | 运行工作进程的断开连接、重启及抢占模拟测试 |
| 15 | 检查旧工作进程是否可以安全地共存 |
| 16 | 更新监控机制、部署策略及运行手册 |
| 17 | 提交变更及正确性证据摘要。 |

在正常情况下，人类只需参与以下环节：

- 关于抢占机制的产品语义决策。
- 重大的架构变更。
- 无法满足的性能或可靠性要求之间的权衡。
- 尚未解决的高风险问题。

其他环节应尽可能由人工智能实现自动化闭环。

---

### 20. 最终交付物应包含哪些内容

我希望将来，当人工智能提交代码合并请求时，除代码差异对比外，还需附带如下报告。

以下内容仅为示例。

##### 功能——作业抢占

| 验证 | 结果 |
|---|---|
| 需求 | 新增 7 项，修改 3 项。 |
| 架构约束 | 已通过 |
| TLA+ 安全性 | 已通过验证，模型为有限模型。 |
| TLA+ 活性 | 已通过，满足规定的公平性假设 |
| 精化 | 通过，指定模型实例 |
| 性质测试 | 100,000 个用例均通过测试。 |
| 差异测试 | 20,000 个用例均通过测试。 |
| 仿真测试 | 10,000 颗种子均已通过检测。 |
| 轨迹校验 | 8,000 条有效记录，0 条无效记录，2 条结果不确定 |
| 变异测试 | 92% |
| 升级兼容性 | V1/V2 版本已通过测试 |
| 性能退化 | P99 +1.8% |

##### 其余假设

- 数据库存储需满足规定的事务隔离语义。
- 工作进程最终能够重新建立连接。
- 外部结果存储需满足约定的可见性要求。

##### 剩余风险

- 因缺少提交事件，两条执行轨迹无法判定。
- 针对节点数量无界的情况，尚未完成演绎证明。
- 极端网络分区环境下的恢复延迟尚未得到充分测量。

**此类报告即本人所认定的 AI 时代真正的“完成定义”。**

---

### 21. 若即刻启动开发，我将遵循何种优先级顺序？

不建议在项目初期投入半年时间构建完备的形式化基础设施。

我将选取一个真实且具备足够复杂度的垂直功能（如作业提交、调度、取消、重试及结果发布）开展研究。

然后分阶段构建。

| 阶段 | 施工内容 | 优先级 |
|---|---|---|
| 第一阶段 | 需求 ID、双层规范、TLA+、TLC、C# 语言及性质测试 | P0 |
| 第二阶段 | TlaLink、映射工具、架构分析工具以及 CI | P0 |
| 第三阶段 | 参考判定器、状态机测试、真实存储测试 | P0 |
| 第四阶段 | 轨迹校验、确定性时间模拟及故障仿真 | P1 |
| 第 5 阶段 | 自动影响分析、反例缩减、模型驱动的测试生成 | P1 |
| 第 6 阶段 | 滚动升级与生产环境轨迹校验 | P1 |
| 第 7 阶段 | PAL-CS、TLAPS：用于关键算法的演绎证明方法 | P2 |
| 第 8 阶段 | 更深入的跨语言精细化自动化处理 | 长期研究 |

---

### 22. 我今天最终选定的技术方案

若我今日着手构建此平台，将按如下方式搭建。

| 领域 | 最终建议 |
|---|---|
| 生产语言 | C# / .NET 11 |
| 仓库 | 单仓库模式 |
| 需求 | Markdown + 结构化元数据 |
| 架构 | ADR 与可执行的架构约束 |
| API | OpenAPI / Protobuf |
| 行为规范 | TLA+ |
| 模型检测 | TLC，按需调用的 Apalache |
| 形式化证明 | TLAPS，按需调用的 PAL-CS |
| 规范集成 | TlaLink 及轻量级自定义扩展 |
| 静态分析 | Roslyn 分析器 |
| 测试平台 | Microsoft.Testing.Platform |
| 单元测试 | MSTest |
| 性质测试 | 主要采用 CsCheck |
| 变异测试 | Stryker.NET |
| 算法验证 | 参考判定器 + Z3 |
| 并发测试 | 受控调度：评估 Coyote 方案的有效性 |
| 分布式测试 | 自定义确定性模拟器 |
| 符合性 | 基于模型的测试 + 轨迹校验 |
| 可观测性 | OpenTelemetry 与语义状态转换事件 |
| AI 工作流 | 按职责隔离，依验证结果推进 |

---

### 最后，我认为在整个系统中，真正值得长期投入的部分是……

经过前几轮讨论，我目前的判断是：对于未来的人工智能软件工程而言，有五项最为重要的长期资产。

1. **经人工确认的需求及架构决策。**
2. **可通过机器验证的行为规范。**
3. **规范与实际实现之间的语义映射。**
4. **具备独立判断实现正确性的验证基础设施。**
5. **长期积累的反例、失败场景以及正确性证据。**

生产代码固然重要，但在人工智能能够以低成本重写大量代码的前提下，上述各项资产的相对价值将持续上升。

或许有一天，在保留外部接口、行为规范、验证系统及历史反例的基础上，我们可以让新一代人工智能重新实现整个调度器或存储引擎，随后通过原有的验证系统对其进行检查。

这也是我认为整个提案中最有价值的长期目标。

**让软件的语义、正确性需求及验证能力具备比任何一代具体实现更长的生命周期。**

## 5 · 用户 · 提问

`04177807-d15f-4750-838d-92e44720bd23` · `user`

我们应该如何对人工智能进行约束与引导？哪些内容应由目录结构及嵌套的 AGENTS.md 文件处理，哪些由技能（Skills）处理，哪些由确定性工具处理，哪些由钩子（Hooks）处理，又哪些由拉取请求（Pull Request）触发的持续集成（CI）检查处理？

## 6 · 助手 · 进度说明

`7d462105-a87a-57a3-ae7c-82a33dc949bc` · `assistant` · `commentary`

首先，我将验证 Codex 和 Copilot CLI 对嵌套指令、技能及钩子的实际支持情况，随后利用前述任务取消示例，阐明各类约束所属层级、执行方式以及在遗漏情况下的兜底机制。

## 7 · 助手 · 最终回答

`9a09e9e8-9c75-5ff8-b220-8851a753db17` · `assistant` · `final`

我认为，此问题实为前述软件开发方法论的另一半。

我们在上一轮解决的是：

> 如何定义软件正确性，以及如何验证软件实现是否满足这些正确性需求。

本轮需解决的是：

> 如何构建工程环境，使 AI 智能体在长期、多轮次、多模型及多人协作场景下，仍能依据该方法论稳定地开发软件。

这属于**智能体测试框架工程**领域。

我的总体设计原则是：

**应尽量减少对 AI 自愿遵循规则的依赖；将可确定性强制执行的约束下沉至工程基础设施，使 AI 的推理能力专注于真正需要判断的领域。**

---

### 1. 整体约束体系

我将采用以下八种机制。

| 机制 | 核心职责 | 可靠性 | 环境成本 |
|---|---|---|---|
| 仓库结构 | 确保正确的开发方式能够自然而然地得以实施 | 中高等级 | 极低 |
| AGENTS.md | 告诉人工智能应当遵循哪些原则 | 中 中等 | 始终处于加载状态 |
| 技能 | 告知 AI 具体任务应如何完成 | 中 中等 | 中 按需 |
| 中 确定性工具 | 中 按确定性顺序执行并检查规则 | 中 高 | 中 极低 |
| 中 智能体钩子 | 中 在恰当时机自动介入 | 中 取决于主机 | 中 低 |
| 中 Git 钩子 | 中 本地提交前进行快速检查 | 中 可绕过 | 无 |
| CI/分支规则 | 强制执行工程质量门禁 | 高 | 无 |
| 人工智能评审员/人工评审 | 检查语义、意图及未形式化的问题 | 取决于判断质量 | 独立的 |

此外，还存在一种更底层的机制：

**权限/沙箱/凭证**，控制人工智能实际具备的操作能力。

```mermaid
flowchart TD
    H["Human Intent"]
    A["AGENTS.md<br/>Principles & Task Routing"]
    S["Skills<br/>Specialized Workflows"]
    R["Repository Structure<br/>Context & Responsibility Boundaries"]
    T["Deterministic Tools<br/>Execution & Verification"]
    K["Agent Hooks<br/>Timely Feedback"]
    G["Git Hooks<br/>Local Quality Checks"]
    C["PR CI<br/>Mandatory Quality Gates"]
    V["Independent Review<br/>Semantic & Design Review"]
    M["Merge"]

    H --> A
    A --> S
    R --> S
    S --> T
    K --> T
    G --> T
    C --> T
    T --> C
    C --> M
    V --> M
```

最重要的规则是：

**同一检查可在多个阶段触发，但检查逻辑仅实现一次。**

例如，TLA+ 验证过程如下：

- AGENTS.md 告知智能体何时需要执行验证。
- 技能指导智能体如何设计模型并分析反例。
- 确定性工具用于执行 TLC。
- 钩子会在修改模型后触发或提示快速检查。
- CI 在合并前强制执行所有必要检查。

切勿在五个不同位置维护五套规范。

---

### 2. 如何确定规则应放置的位置

我建议使用以下决策流程。

```mermaid
flowchart TD
    A["An Engineering Rule"]
    B{"Can violations be eliminated via types or architecture?"}
    C["Type System, Project Dependencies, API Design"]
    D{"Can it be checked deterministically?"}
    E["Analyzer / CLI / Test"]
    F{"Must it be satisfied before merge?"}
    G["Required CI Check"]
    H{"Is immediate feedback needed?"}
    I["Hook / IDE / Compiler"]
    J{"Does it belong to a task-specific method?"}
    K["Skill"]
    L{"Is it a long-term guiding principle?"}
    M["AGENTS.md"]
    N["Independent AI Review / Human Review"]

    A --> B
    B -->|Yes| C
    B -->|No| D
    D -->|Yes| E
    E --> F
    F -->|Yes| G
    E --> H
    H -->|Yes| I
    D -->|No| J
    J -->|Yes| K
    J -->|No| L
    L -->|Yes| M
    L -->|No| N
```

以下是一些具体示例。

| 规则 | 最佳实施方案 |
|---|---|
| 领域不得依赖数据库 | 项目引用约束 + 分析器 + CI |
| 禁止直接调用 `DateTime.UtcNow` | Roslyn 分析器 |
| 在修改 API 时，需考虑其行为语义。 | AGENTS.md 与技能 |
| 如何建立 TLA+ 精化映射 | 技能 |
| 每个托管 API 都必须具备行为规范。 | 确定性工具 + CI |
| TLA+ 模型必须通过 TLC 验证。 | CLI + CI |
| 如何分析 TLC 反例 | 技能 |
| 在修改关键协议后，AI 应立即进行验证。 | 钩子 |
| 严禁让 AI 擅自放宽不变量。 | 检查 + 审核人 + 必须获得批准 |
| 禁止直接推送到主分支。 | 分支规则 |
| 智能体不得访问生产数据库。 | 凭证 / 身份与访问管理 / 沙盒环境 |
| 该架构是否适配五年增长需求。 | 智能体与人工协作。 |
| 测试是否真正体现了需求 | 独立审核员 + 变异测试 |
| 所有变更必须格式化。 | 格式化工具与持续集成。 |
| 如何设计确定性仿真测试。 | 技能 |
| 是否存在过期的验证证据。 | 确定性工具 + CI |

---

### 3. 仓库结构：隐式约束的第一层

经过重新考虑，我将对上一轮建议的目录结构做出较为重大的调整。

上一轮的组织方式更侧重于按技术资产类型分类：

```text
specs/
src/
tests/
verification/
```

对于大规模的自主人工智能开发，我现在更倾向于**先按语义组件组织，再在组件内部按技术资产划分**。

#### 3.1 推荐的目录结构

```text
Platform/
├── AGENTS.md
├── Platform.slnx
├── Directory.Build.props
├── Directory.Packages.props
├── global.json
│
├── .agents/
│   └── skills/
│       ├── feature-development/
│       ├── requirements-analysis/
│       ├── tla-modeling/
│       ├── refinement/
│       ├── component-implementation/
│       ├── verification/
│       ├── incident-analysis/
│       └── specification-review/
│
├── .github/
│   ├── workflows/
│   ├── CODEOWNERS
│   └── hooks/
│
├── architecture/
│   ├── AGENTS.md
│   ├── constraints/
│   ├── decisions/
│   ├── deployment/
│   └── failure-model/
│
├── system/
│   ├── AGENTS.md
│   ├── requirements/
│   ├── contracts/
│   ├── models/
│   ├── composition/
│   └── acceptance/
│
├── components/
│   ├── AGENTS.md
│   │
│   ├── Scheduling/
│   │   ├── AGENTS.md
│   │   ├── component.yaml
│   │   ├── requirements/
│   │   ├── contracts/
│   │   ├── models/
│   │   ├── design/
│   │   ├── src/
│   │   ├── tests/
│   │   └── verification/
│   │
│   ├── JobManagement/
│   ├── ResourceManagement/
│   ├── Leases/
│   ├── Storage/
│   └── Execution/
│
├── protocols/
│   ├── AGENTS.md
│   ├── Scheduling/
│   ├── LeaseRecovery/
│   └── ResultPublication/
│
├── hosts/
│   ├── ApiServer/
│   ├── ControlPlane/
│   └── Worker/
│
├── engineering/
│   ├── AGENTS.md
│   ├── cli/
│   ├── analyzers/
│   ├── policies/
│   ├── simulation/
│   ├── verification/
│   └── agent-integration/
│
├── deployment/
└── operations/
```

#### 3.2 为何要这样设计

当 AI 需要修改调度器时，可直接在相邻目录中查找相关文件。

- 调度器需求。
- 调度器接口。
- 调度器 TLA+ 模型。
- 调度器设计决策。
- 调度器 C# 实现。
- 调度器测试。
- 调度器的验证证据及映射关系。

这显著降低了 AI 搜索上下文时遗漏相关文件的可能性。

跨组件协议被单独存放于 `protocols/` 目录，以避免强制将其归属于任一特定组件。

物理进程入口点被放置于 `hosts/` 目录，以继续保持逻辑组件与部署单元的独立性。

#### 3.3 组件边界本身应具备可执行性

例如：

```yaml
id: Scheduling

kind: component

dependencies:
  - ResourceManagement.Contracts
  - Leases.Contracts
  - JobManagement.Contracts

ownedState:
  - SchedulingQueue
  - PlacementDecision

models:
  - models/Scheduler.tla

protocols:
  - Scheduling
  - LeaseRecovery

verification:
  minimum: V3
```

确定性工具负责比较以下内容：

- 声明的依赖项。
- 实际的 `.csproj` 引用。
- Roslyn 解析出的符号依赖。
- 实际 API 与行为模型。
- 组件验证需求。

因此，该目录结构既服务于 AI 上下文检索，也服务于架构校验。

---

### 4. AGENTS.md 文件中应包含哪些内容

我认为，AGENTS.md 文件应置于如下位置：

**在当前作用域内长期适用的指导原则，这些原则应在每项任务中告知智能体。**

不要将其写成一本软件工程教科书。

#### 4.1 Root AGENTS.md

根目录主要涵盖六项内容。

1. 系统开发理念。
2. 仓库导航。
3. 规范间的权限关系。
4. 任务分类与技能路由。
5. 智能体决策权限。
6. 完成标准。

我将采用如下类似格式进行撰写。

```markdown
# Engineering Instructions

## Development Model

Develop the system through top-down semantic modeling
and progressive refinement.

Human-approved requirements and architectural constraints
define the intended behavior and design boundaries.

Engineering contracts define interfaces.
TLA+ specifications define behavioral semantics.
Implementations must conform to both.

## Before Making Changes

Run `./eng context` for the affected area.

Identify the owning component, applicable requirements,
behavioral specifications, architectural constraints,
and affected protocols.

## Task Routing

- New behavior or changed semantics
  Use feature-development.

- Distributed protocol changes
  Use tla-modeling and refinement.

- Implementation within an existing contract
  Use component-implementation.

- Production incidents
  Use incident-analysis.

- Independent compliance review
  Use specification-review.

## Authority

Preserve existing approved guarantees.

When a requirement conflicts with an implementation,
identify the conflict and provide a counterexample
or supporting evidence.

Do not silently weaken specifications, verification
policies, or acceptance criteria.

## Verification

Use `./eng verify --affected` before completion.

Report failed, skipped, inconclusive, and unavailable
checks accurately.

## Completion

Include the behavioral impact, affected requirements,
verification results, and remaining assumptions.
```

此处，`./eng` 是我推荐的统一工程入口点，其详细构建方式将在后文阐述。

请注意，此处并未提及以下内容：

- TLA+ 语法教程。
- C# 编码标准完整汇编。
- 如何使用 CsCheck。
- 如何配置 PostgreSQL。
- 各类测试的详细步骤。
- 所有架构决策的完整内容。

此信息可按需获取。

---

#### 4.2 嵌套的 AGENTS.md

嵌套的 AGENTS.md 应体现局部知识与具体实现细节。

例如：

##### `components/AGENTS.md`

```markdown
# Component Development

Each component owns its declared state and public
behavioral contract.

Use component.yaml to discover dependencies,
owned state, and verification requirements.

Access other components through their declared contracts.

Changes to observable behavior require an impact
assessment of dependent components and protocols.
```

##### `components/Leases/AGENTS.md`

```markdown
# Lease Management

Lease ownership is authoritative only at the
designated persistence boundary.

A locally observed lease does not establish current
authority to publish external effects.

Review the LeaseRecovery and ResultPublication
protocols when changing lease semantics.

Use the lease simulation fixtures for expiration,
renewal, recovery, and stale-owner scenarios.

The authoritative behavioral model is
models/LeaseManager.tla.
```

##### `protocols/AGENTS.md`

```markdown
# Distributed Protocols

Model externally observable behavior separately from
internal coordination.

State delivery, persistence, failure, and fairness
assumptions explicitly.

Preserve the refinement mapping when introducing
additional protocol states.

Include a reachable successful execution and relevant
failure executions for each protocol.
```

##### `engineering/AGENTS.md`

```markdown
# Engineering Infrastructure

Verification infrastructure is shared across components.

Changes to verification behavior must include tests
demonstrating rejection of known invalid examples.

Preserve machine-readable diagnostics and stable
identifiers consumed by automation.
```

---

#### 4.3 一个容易被忽视的实际问题

不同的智能体在加载嵌套的 AGENTS.md 文件时存在差异。

我刚刚重新核对了官方文档：

- Codex 在启动时会从项目根目录加载路径上所有指令，其中位于当前工作目录附近的指令会具有更高的本地优先级，同时这些指令的总大小也是有限制的。genui{"citation":{"ref":"turn795483999view0"}}
- Copilot CLI 还能在其操作的文件路径中检测到嵌套的指令文件，并支持匹配名为 `*.instructions.md` 的文件。genui{"citation":{"ref":"turn159704508view0"}}

这意味着，当从仓库根目录启动智能体并使其编辑深层子目录中的文件时，不能假设所有客户端都会自动加载相同的本地指令。

因此，我还会额外构建以下内容：

```bash
./eng context components/Leases
```

它能够以确定性方式发现并返回：

- 所有适用的 AGENTS.md 文件。
- 当前组件的描述符。
- 当前组件的行为规范。
- 重要的架构决策。
- 相关的跨组件协议。
- 适用的验证策略。

这将使其在未来与 Codex、Copilot CLI 以及其他 Code 智能体具有更好的兼容性。

---

#### 4.4 AGENTS.md 长度建议

这些是我提出的工程预算建议，而非客户设定的限制。

| 文件 | 推荐规模 |
|---|---:|
| 根目录 AGENTS.md | 600 至 1,500 个 token |
| 顶层目录 AGENTS.md | 300 至 800 个 token |
| 组件 AGENTS.md | 200 至 600 个 token |
| 每个任务加载的项目说明 | 应尽可能将上下文保持在约 3,000 个 token。 |

对于无需特殊知识的组件，无需仅为了形式统一而专门创建 AGENTS.md 文件。

---

### 5. 技能应包含哪些内容

技能最适于承载**特定任务所需的领域知识、工作流步骤及判断方法**。

Codex 的技能采用渐进式加载机制：初始阶段主要依据名称和描述进行匹配，仅在真正使用时才加载完整内容。目前，Copilot CLI 和 Codex 均支持仓库级别的 `.agents/skills` 目录。

因此，核心技能可构建为跨智能体共享的资产。

#### 5.1 我推荐的技能组合

| 技能 | 触发场景 | 核心职责 |
|---|---|---|
| `feature-development` | 新功能与行为变更 | 协调管理产品的全生命周期 |
| `requirements-analysis` | 新增需求、模糊需求 | 发现遗漏与冲突 |
| `architecture-design` | 新增组件、架构调整 | 职责、状态归属及依赖关系 |
| `tla-modeling` | 新增协议规范、状态机变更 | 建模、性质、失效假设 |
| `refinement` | 从抽象到具体的设计变更 | 映射、精化与验证 |
| `component-implementation` | 在现有契约下实现代码 | C# 工程实践 |
| `verification-design` | 设计验证方案 | 判定器、PBT 及覆盖策略 |
| `simulation-testing` | 分布式并发与故障 | 仿真与故障注入 |
| `counterexample-analysis` | 验证失败 | 缩减与阐释反例 |
| `specification-review` | 独立评审 | 规范与实现的一致性 |
| `incident-analysis` | 生产事故 | 重放、修复、回归问题 |
| `release-validation` | 版本发布与升级 | 兼容性、恢复能力与部署方案 |

没有必要为每个组件都开发单独的技能组件。

例如，调度器与租约管理器可共享 `tla-modeling`，各组件自身的规范及 AGENTS.md 文件则提供本地差异。

---

#### 5.2 技能与确定性工具之间的界限

以 `tla-modeling` 为例。

```text
.agents/skills/tla-modeling/
├── SKILL.md
├── references/
│   ├── abstraction.md
│   ├── safety-liveness.md
│   ├── fairness.md
│   ├── failure-modeling.md
│   └── state-explosion.md
├── examples/
│   ├── lease/
│   └── cancellation/
└── templates/
    ├── Module.tla
    └── Model.cfg
```

SKILL.md 的主要内容：

```markdown
---
name: tla-modeling
description: >
  Design or modify TLA+ behavioral specifications
  for stateful APIs and distributed protocols.
---

## Workflow

1. Identify externally observable behavior.
2. Define abstract state and environmental assumptions.
3. Define initial states and actions.
4. Derive safety and progress properties.
5. Construct representative finite model instances.
6. Check reachability and meaningful action coverage.
7. Run the model checker.
8. Analyze counterexamples.
9. Record assumptions and verification boundaries.

## Commands

Use `./eng model check --component <name>`.

Use `./eng model coverage --component <name>`.

Use `./eng model counterexample <run-id>`.

## Completion

Provide the model, properties, representative
executions, assumptions, and verification results.
```

该技能负责引导人工智能的判断。

以下工作应当交由确定性工具来完成：

- 定位 TLC。
- 下载并固定工具版本。
- 生成命令行参数。
- 调用 Java 程序。
- 检查退出码。
- 提取反例。
- 计算模型输入哈希值。
- 生成验证结果。
- 检查是否已运行所需的模型配置。
- 判断验证结果是否已失效。

无需每次都为此工作消耗人工智能推理资源。

---

#### 5.3 一项编排技能加多项专业技能

我建议将 `feature-development` 设计为编排技能。

其内部工作流逻辑如下：

```mermaid
flowchart TD
    A["Feature Request"]
    B["Impact Analysis"]
    C{"Does external behavior change?"}
    D["Requirements Analysis"]
    E["TLA+ Modeling"]
    F{"Are internal protocol changes needed?"}
    G["Architecture and Refinement"]
    H["Verification Design"]
    I["C# Implementation"]
    J["Affected Verification"]
    K["Compliance Review"]

    A --> B --> C
    C -->|Yes| D --> E --> F
    C -->|No| F
    F -->|Yes| G --> H
    F -->|No| H
    H --> I --> J --> K
```

切勿强制每个小任务都经过完整工作流。

例如：

| 任务 | 应遵循的工作流 |
|---|---|
| 修正拼写错误 | 格式检查与文档审核 |
| 重构内部数据结构 | 实现测试 + 回归测试 + 性质测试 |
| 优化调度算法 | 判定器 + 性能相关模型检测 |
| 修改租约语义 | 需求 + 模型 + 精化 + 故障模拟 |
| 修改跨区域一致性协议 | 完整工作流 |

该技能可自主选择任务路径，但最终需执行的检查应由确定性策略及变更影响分析决定。

---

### 6. 确定性工具：我认为最值得投入的部分

若由我分配开发此 AI 工程基础设施的预算，将优先构建统一的工程 CLI。

暂将其命名为 `eng`。

我建议使用 C#/.NET 实现它，并提供 Windows 和 Linux 入口点。

AI 仅需记忆少量稳定指令，而底层工具可自由替换。

#### 6.1 推荐命令系统

```bash
./eng context
./eng context --component Scheduling

./eng impact --base main
./eng impact --json

./eng requirements check
./eng architecture check

./eng contract check
./eng contract diff

./eng model check
./eng model coverage
./eng model refinement

./eng mapping check
./eng build
./eng test
./eng test --affected
./eng test --properties
./eng test --mutation

./eng simulate
./eng simulate --seed 12345
./eng simulate --replay failure.json

./eng trace validate

./eng verify --quick
./eng verify --affected
./eng verify --full

./eng evidence status
./eng evidence report
```

该 CLI 还可进一步封装：

- `dotnet build`
- `dotnet test`
- Roslyn
- TLC
- TLAPS
- TlaLink
- Stryker.NET
- CsCheck
- 确定性仿真框架
- 模式校验
- 架构检查

AI 无需理解底层工具在安装、配置及调用方式上的所有差异。

---

#### 6.2 三个最重要的命令

##### `eng context`

解决了 AI 不知该读取哪些数据的问题。

例如：

```json
{
  "component": "Leases",
  "requirements": [
    "LEASE-001",
    "LEASE-007"
  ],
  "models": [
    "models/LeaseManager.tla"
  ],
  "protocols": [
    "LeaseRecovery",
    "ResultPublication"
  ],
  "instructions": [
    "AGENTS.md",
    "components/AGENTS.md",
    "components/Leases/AGENTS.md"
  ],
  "verificationLevel": "V4"
}
```

##### `eng impact`

解决了 AI 无法识别哪些位置会受到变更影响的问题。

```json
{
  "changedComponents": [
    "Leases"
  ],
  "affectedComponents": [
    "Scheduling",
    "Execution"
  ],
  "affectedProtocols": [
    "LeaseRecovery",
    "ResultPublication"
  ],
  "requiredChecks": [
    "lease-model",
    "scheduler-integration",
    "stale-worker-simulation",
    "result-publication-trace"
  ]
}
```

##### `eng verify --affected`

解决了 AI 无法确定应运行哪些测试的问题。

该工具会根据影响分析结果自动安排验证。

当依赖信息不足或无法可靠分析时，系统会自动扩展验证作用域。

**这三种命令实际上能显著减轻智能体在项目知识处理上的内存负担。**

---

#### 6.3 诊断信息应专为 AI 设计

普通检查工具通常仅返回：

```text
Verification failed.
```

对 AI 而言，此类输出效率极低。

我希望每个自定义检查都支持结构化诊断信息。

```json
{
  "id": "SPEC0042",
  "severity": "error",
  "component": "Leases",
  "message": "Missing behavioral mapping",
  "subject": "ILeaseManager.RenewAsync",
  "expected": "A mapped behavioral action",
  "relatedFiles": [
    "contracts/ILeaseManager.cs",
    "models/LeaseManager.tla"
  ],
  "suggestedSkill": "tla-modeling",
  "recheck": "./eng mapping check"
}
```

此类工具类似于一种贯穿 AI 软件开发生命周期的编译器诊断机制。

它既能检测错误，又能引导 AI 自主完成修复。

---

### 7. 钩子应具备哪些功能

此处需区分两种类型的钩子：

- 智能体生命周期钩子。
- Git 钩子。

这两种方式服务于不同的目的。

#### 7.1 智能体钩子

Codex 目前支持 `SessionStart`、`PreToolUse`、`PostToolUse` 和 `Stop` 等生命周期事件。Copilot 还提供了工具执行前后的钩子功能，并在某些情况下支持预先拒绝调用机制。具体事件及行为会因宿主环境的不同而有所差异。genui{"citation":{"refs":["turn377145595view0","turn370952026search0"]}}

我将按如下方式分配它们。

| 钩子 | 推荐行为 |
|---|---|
| SessionStart | 检查工作区、工具版本、当前变更及现有故障。 |
| UserPromptSubmit | 可选地识别任务类别及相关上下文。 |
| PreToolUse | 对高风险操作执行快速拦截或提醒。 |
| PostToolUse | 检测修改作用域，更新受影响的组件。 |
| PreCompact | 保存必要的任务状态及未决问题。 |
| PostCompact | 恢复任务摘要、约束条件及验证状态。 |
| SubagentStop | 收集子任务产物及验证结果。 |
| 停止 | 检查当前更改是否需要验证证据。 |

若主机缺少对应事件，可通过相同 CLI 在其他时机执行。

---

#### 7.2 SessionStart 钩子

我会让它运行一个非常轻量级的命令：

```bash
./eng agent start --json
```

输出如下：

```text
Workspace ready.

Active changes:
- components/Leases/
- protocols/LeaseRecovery/

Affected guarantees:
- LEASE-007
- JOB-017

Outstanding verification:
- LeaseRecovery model
- StaleWorker simulation

Existing worktree modifications detected.
Preserve unrelated changes.
```

因此，即使出现以下情况：

- 新智能体接管。
- 上下文压缩。
- 模型切换。
- 会话中断后重启。

AI 也能快速恢复必要的工程上下文。

---

#### 7.3 PreToolUse 钩子

适用于快速、高信噪比的拦截场景。

例如：

- 在修改已获批的需求时发出提醒。
- 在修改受保护的 TLA+ 性质时发出提醒。
- 在修改 CI 验证策略时发出提醒。
- 在直接编辑自动生成的文件时发出提醒。
- 检查是否即将执行与当前任务无关的高风险操作。

然而，真正的权限控制边界不应仅由钩子来保障。

例如，Codex 官方文档明确指出，当某些 `PreToolUse` 钩子出现错误、超时或返回格式错误的响应时，工具调用仍可能继续进行。

因此：

| 限制措施 | 可靠的实现方式 |
|---|---|
| 无法访问生产环境 | 请勿提供生产环境凭证。 |
| 无法修改主分支 | 分支规则 |
| 无法直接部署 | 部署环境保护 |
| 不得单方面批准规格变更 | 独立的审批权限 |
| 无法修改质量门禁 | 受保护的 CI 配置及外部策略 |

钩子用于尽早发现错误，避免无效工作。

权限系统负责实施真正的访问控制。

---

#### 7.4 PostToolUse 钩子

在此处，务必谨慎控制执行成本。

建议：

| 已修改 | 钩子行为 |
|---|---|
| 修改 `.cs` 文件 | 更新受影响的组件，读取快速诊断信息。 |
| 修改 `.tla` 文件。 | 执行语法检查与参考资料核对。 |
| 修改 OpenAPI 接口。 | 执行模式检查。 |
| 修改 `.csproj` 文件。 | 更新依赖关系图。 |
| 修改 `component.yaml` 文件。 | 检查描述符文件。 |
| 修改架构策略。 | 将相关验证证据标记为失效。 |
| 修改需求。 | 提示受影响的模型及验收标准。 |

切勿在每次修改单个 C# 文件时运行整个解决方案的所有测试用例。

并且，在每次编辑 TLA+ 时，都不要运行耗时数十分钟的完整 TLC 检查。

推荐实践：

- 防抖。
- 增量缓存。
- 后台检查。
- 合并连续修改。
- 仅反馈新增的诊断信息。

---

#### 7.5 停止钩子

"停止钩子”非常适合用于捕捉智能体过早宣布任务已完成的情况。

例如：

```text
Completion check:

Changed:
- LeaseManager.cs
- LeaseManagerTests.cs

Required:
- Build                    PASS
- Unit Tests               PASS
- Lease Properties         PASS
- LeaseRecovery Model      STALE
- StaleWorker Simulation   NOT RUN
```

若主机支持，它可以要求智能体继续完成缺失的验证。

然而，必须避免无限循环。

如果测试环境不可用、某个工具存在缺陷，或者继续重试也无法获取新信息，则应允许报告明确未完成的项目。

此外，停止钩子本身不适合独立进行判断：

- 需求是否合理。
- 新设计方案是否真正正确。
- 业务语义是否符合用户预期。

这些仍需借助人工智能或人工判断。

---

### 8. Git 钩子应具备的功能

Git 钩子的首要职责是缩短反馈周期。

#### 提交前检查

建议控制在十秒以内：

- 格式校验。
- 文件结构与命名规范。
- 基础模式校验。
- 轻量级架构检查。
- 明显的映射错误。
- 生成文件的一致性。

#### 推送前操作

可能开销稍大：

- 受影响项目的编译。
- 快速的单元测试。
- 受影响的性质测试。
- 快速模型检测。
- 契约兼容性检查。

Git 钩子可被跳过，因此不能作为确保合并正确性的唯一保障。

无论是人类开发者还是 AI 智能体，均应调用完全相同的工程检查逻辑。

---

### 9. PR 触发的 CI 应完成哪些工作

CI 是整个系统中最重要的强制边界。

我会将检查分为若干组。

#### 9.1 必检项

| 检查 | 内容已审核通过 |
|---|---|
| `policy-integrity` | 验证策略、工具配置及所需检查项的完整性 |
| `requirements` | 需求引用与链接完整性 |
| `architecture` | 项目引用、分层结构、归属关系及依赖关系 |
| `contracts` | API 模式与兼容性 |
| `specification` | TLA+ 语法与模型检测 |
| `refinement` | 受影响的精化关系 |
| `conformance` | 模型到实现的映射与追溯 |
| `build` | C# 编译与分析器 |
| `tests` | 单元测试、集成测试与属性基于测试（PBT） |
| `simulation` | 必需的分布式仿真 |
| `evidence` | 验证覆盖范围、证据的完整性及有效性 |

基于 GitHub 规则集，可配置必要的状态检查与代码责任主体评审，使其成为合并请求的必备条件。

针对您的用例，我将设计一个始终执行的汇总检查：

```text
engineering-gate
```

它基于当前拉取请求的可信影响分析结果，判定所有必要任务是否真正完成。

此举可防止某些路径过滤器或条件执行导致本应运行的检查被跳过。

如果使用合并队列，还需涵盖 `merge_group` 事件。genui{"citation":{"ref":"turn606961661search0"}}

---

#### 9.2 CI 必须禁止 AI 通过削弱验证机制来完成任务

这是整个系统中一个极其关键的部分。

例如，为修复失败的测试用例，AI 可能会：

- 删除测试用例。
- 放宽断言条件。
- 删除 TLA+ 不变量。
- 缩小模型状态空间。
- 强化环境假设。
- 添加 `[Ignore]`。
- 禁用分析器。
- 降低变异分数要求。
- 修改 CI 配置，使某些任务不再执行。
- 修改映射关系以规避现有约束。

此类修改有时确属合理，故不可一概禁止。

然而，应将其识别为独立的变更类别。

| 变更 | 处理策略 |
|---|---|
| 添加不变量 | 常规验证 |
| 删除不变量 | 触发规范评审 |
| 修改不变量 | 与已批准的语义规范进行比对 |
| 缩小模型作用域 | 标记验证强度变更 |
| 删除测试用例 | 检查需求覆盖范围变更 |
| 添加测试跳过项 | 要求提供说明 |
| 修改验证策略 | 受保护的独立审批流程 |
| 修改 CI 工作流 | 受保护的独立审批流程 |
| 修改经人工确认的需求 | 显性语义变更评审 |

此处是一个关键的实现细节：

**不能仅依赖 PR 自身提交的验证规则来判断该 PR 是否符合验证规则。**

核心门控、所需检查集及验证策略应由可信基线或独立的受保护工程基础设施提供。

否则，AI 可同时修改答案与评分标准。

---

### 10. AI 评审员应具体负责哪些工作

AI 评审员仍极具价值，但我不会让它们耗费大量推理能力去处理工具已能准确判定的事项。

#### 10.1 无需 AI 评审员重复处理的内容

- 缩进格式
- 文件命名
- C# 语法
- 可空性警告
- 分析器已强制执行的架构规则
- 确定性模式校验
- 映射关系已由现有工具完全覆盖

#### 10.2 需 AI 评审员深入审查的内容

| 评审员 | 评审重点 |
|---|---|
| 需求评审员 | 是否误解了人类提出的需求 |
| 规范审核员 | 该模型是否遗漏了重要行为 |
| 精化审核员 | 抽象状态映射是否合理 |
| 实施审核员 | 实际原子性与副作用是否与模型描述一致 |
| 测试审核员 | 测试是否存在与实现代码相同的错误假设 |
| 架构评审员 | 新设计是否会损害长期架构 |
| 可靠性审核员 | 是否遗漏了生产故障及升级场景 |

例如：

```text
JOB-017 requires that cancellation prevent result
publication.

The model assumes publication is atomic with the
persistent state transition.

The implementation makes the result externally
accessible before the transaction commits.

A worker can expose a result after cancellation
has already succeeded.
```

这类问题正是我希望规范合规性评审员能够发现的。

编译器、普通的单元测试，甚至是本地的 TLA+ 模型，都可能无法捕捉到这种跨层假设错误。

对于重要问题，我会要求评审员尽可能提供详尽的信息：

- 对应需求。
- 对应性质。
- 具体代码位置。
- 可行的反例执行轨迹。
- 建议添加的验证方法。

AI 评审结果可能会引发进一步的检查或审批；我不建议仅将模型的主观评分作为合并代码的唯一依据。

---

### 11. 通过完整示例说明各机制如何协同工作

假设有人提出如下建议：

> 添加租约续签功能，使工作节点能够续签租约；而已失去执行权限的工作节点无法使用旧令牌重新获得执行权限。

整个系统应如此运作。

| 步骤 | 责任机制 | 行为 |
|---|---|---|
| 1 | 根 AGENTS.md | 视为行为语义变更 |
| 2 | `feature-development` 技能 | 编排开发工作流 |
| 3 | `eng context` | 查找租约、调度器及工作节点的规范 |
| 4 | 嵌套 AGENTS.md | 提供关于代次编号及围栏技术的本地知识 |
| 5 | `requirements-analysis` 技能 | 明确续期与到期竞态的语义 |
| 6 | `tla-modeling` 技能 | 添加“续订”操作及相关性质 |
| 7 | PostToolUse 钩子 | 快速检查 TLA+ 文件 |
| 8 | `eng model check` | 执行 TLC |
| 9 | `refinement` 技能 | 明确持久化更新与代次编号的映射关系 |
| 10 | `verification-design` 技能 | 设计独立的验收测试和性质测试 |
| 11 | 实现能力 | 实现 C# 功能 |
| 12 | Roslyn 分析器 | 检查依赖关系及时间源约束 |
| 13 | `eng simulate` | 模拟过期、断开连接及重新分配 |
| 14 | 停止钩子 | 查找缺失的验证 |
| 15 | Git 钩子 | 快速提交检查 |
| 16 | PR CI | 在干净环境中重新验证 |
| 17 | AI 评审员 | 评审续租是否会使旧租约恢复生效 |
| 18 | 分支规则 | 强制执行必要的检查与审批 |

如果 AI 首轮未执行 `eng simulate` 命令：

- Stop Hook 有机会捕获该问题。
- Pre-push Hook 有机会捕获该问题。
- PR CI 必须捕获该问题。

如果 AI 甚至未意识到需为旧 Token 构建模型：

- Skill 有机会引导其修正。
- 组件 AGENTS.md 提供相关提示。
- 独立评审员有机会发现该问题。
- 现有的模型性质（禁止旧令牌）及回归反例提供了进一步的约束。

唯有如此，系统才具备足够的鲁棒性。

---

### 12. 我还要补充一个常被忽视的机制：验证证据失效

AI 经常遇到的一个问题是：

> 我已经运行了测试。

但随后代码又被修改了。

因此，不能仅记录某项任务曾通过一次。

您应准确记录该结果适用的具体输入。

```json
{
  "check": "LeaseRecoveryModel",
  "status": "Passed",
  "inputs": {
    "model": "sha256:...",
    "configuration": "sha256:...",
    "properties": "sha256:...",
    "dependencies": "sha256:...",
    "toolchain": "sha256:..."
  }
}
```

一旦相关输入发生变更，验证证据应自动失效。

```mermaid
flowchart TD
    A["Modify LeaseManager.tla"]
    B["Compute Dependency Impact"]
    C["Lease Model Evidence Invalidated"]
    D["Protocol Refinement Evidence Invalidated"]
    E["Related Trace Validation Evidence Invalidated"]
    F["Re-execute Affected Checks"]
    G["Produce New Verification Evidence"]

    A --> B
    B --> C --> F
    B --> D --> F
    B --> E --> F
    F --> G
```

方式如下：

- 钩子可及时告知 AI 哪些验证需要重新运行。
- AI 无需每次都重新运行整个项目。
- CI 可判定证据是否依然有效。
- 智能体切换后，任务状态亦可恢复。

在此，我们可以直接利用前文所述的 TlaLink 中已有的部分证据管理功能。

---

### 13. 如何防止智能体文件与技能文件规模持续膨胀

我建议建立一种持续演进机制。

每当观察到人工智能出现错误时，请按以下顺序考虑应对方案。

| 优先级 | 处理策略 |
|---|---|
| 1 | 修改 API 或类型设计，以消除出错的可能性。 |
| 2 | 添加确定性检查。 |
| 3 | 添加回归测试或模型性质验证。 |
| 4 | 添加自动触发检查的钩子。 |
| 5 | 优化该技能的工作流。 |
| 6 | 仅在万不得已时，才考虑添加 AGENTS.md 规则。 |

例如，人工智能反复忘记将 `CancellationToken` 传递给异步操作。

无需在智能体文档中反复强调此点。

优先检查现有的分析器是否能够处理该问题，或者自行编写 Roslyn 分析器。

或者，例如，AI 会因过于严格的公平性假设，导致 TLA+ 中的活性（liveness）被反复判定为成立。

这类问题较难通过纯粹的确定性方法来做出判断，因此适合采用以下处理方式：

- 更新 `tla-modeling` 技能。
- 添加公平性假设变更检测功能。
- 更新规范评审人员的评审需求。

**当某条规则需要反复依赖提示才能生效时，通常说明该工程基础设施还存在优化空间。**

---

### 14. 如果我真的要构建这个系统，我会按照什么顺序进行投资？

| 优先级 | 优先级 | 建设内容 |
|---|---|---|
| P0 | 组件化目录结构 | 确立稳定的上下文边界 |
| P0 | 简洁的组件与智能体结构.md | 统一工作原则 |
| P0 | `eng context` | 自动检索相关背景信息 |
| P0 | `eng verify` | 统一的验证入口 |
| P0 | Roslyn 分析器与架构检查 | 避免重复出现的基础性错误 |
| P0 | 必需的 CI 规则与分支管理规范 | 设立强制性检查关卡 |
| P0 | 核心技能 | 提供专用工作流 |
| P1 | `eng impact` | 降低验证成本并减少遗漏 |
| P1 | TlaLink 集成 | 关联规范、代码与证据 |
| P1 | 停止/PostToolUse 钩子 | 尽早发现遗漏 |
| P1 | 规范符合性审查器 | 检测跨层语义偏差 |
| P1 | 验证证据缓存与失效处理 | 支持长期自主开发 |
| P2 | 自动反例缩减与测试生成 | 提升自主修复能力 |
| P2 | 智能体与 MCP 的全面集成 | 在多个客户端中重复使用 |
| P2 | 高级智能体协同调度技术 | 进一步提升吞吐量 |

对于第一个版本来说，只需要六项核心技能即可：

- `feature-development`
- `tla-modeling`
- `refinement`
- `component-implementation`
- `verification-design`
- `specification-review`

以及三个核心工程命令：

```bash
./eng context
./eng impact
./eng verify
```

---

### 15. 我的最终结论

如果将整个系统归纳为责任分配表，我会将其定义如下：

| 机制 | 其应回答的问题 |
|---|---|
| **仓库结构** | 相关的知识与代码存放于何处？ |
| **AGENTS.md** | 在此处工作时必须掌握哪些内容？ |
| **技能** | 此类任务应如何专业地完成？ |
| **确定性工具** | 如何准确执行并做出判定？ |
| **钩子** | 何时应自动触发提醒或检查？ |
| **CI** | 哪些未满足的条件会阻止合并操作？ |
| **权限设置** | 哪些操作从根本上是不被允许的？ |
| **AI 评审员** | 哪些语义错误目前尚未被机械验证所覆盖？ |
| **人类** | 我们真正想要的是什么？又愿意承担哪些风险呢？ |

从长远来看，我希望这一工程系统能够发展到如下状态：

即使底层的模型明天发生了变化——从 Codex 切换到 Copilot CLI，或者甚至换成你基于 ACP 自行开发的智能体——整个软件开发方法论依然有效。

仅需调整智能体的指令发现、技能加载、钩子及工具调用接口。

需求、TLA+ 模型、架构规则、测试系统、验证工具、反例以及 CI 门禁均会被持续复用。

**归根结底，软件开发过程本身应当成为一个可执行、可验证且能够持续演进的软件系统。**
