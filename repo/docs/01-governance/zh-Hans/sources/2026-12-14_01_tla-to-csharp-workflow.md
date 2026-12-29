# 从 TLA 到 C# 的开发流程

> [中文目录](../index.md) · [原文](../../../00-human-input/2026-12-14_01_tla-to-csharp-workflow.json) · 原始资料的简体中文译本，请以原文及原作者的表述为准。

[原始会话](https://chatgpt.com/share/6b1f7e94-ff58-83e8-b792-4b9359411f68)

## 1 · 用户 · 提问

`7b5e3696-310a-4b7a-a526-459c86504b36` · `user`

我们就如何在新时代构建端到端的工作流程进行了多轮讨论，这些讨论从需求分析、TLA+ 建模开始，一直延伸到让人工智能来完成程序编写和测试工作。请整理并分享你们最新、最优秀、优化程度最高的见解。我们需要明确一点：这个项目首先涉及人类提出的需求以及人类设定的架构约束，这些因素共同构成了 TLA+ 模型；随后在此基础上进行工程设计，最终使用 C#（.NET 11）实现相应的功能，整个过程涵盖了软件开发的完整生命周期。那么，这种工作流程应该如何设计呢？让我们来探讨一下。

这类软件主要属于大规模后端系统，比如 XXX 平台之类的——在物理结构上被拆分为多个服务模块，但又不像那些由大量微服务构成的纯业务系统。它们的本质更接近于典型的基础设施平台。

## 2 · 助手 · 进度说明

`122509c0-99f8-5bf6-a22f-db89645e7190` · `assistant` · `commentary`

首先，我将回顾我们之前讨论过的一些方法，然后核实 TLA+、C# 以及 .NET 11 相关工具的当前使用状况。重点将放在探讨在多服务基础设施平台上，我们如何能够从需求分析阶段开始，一路追踪到实现、测试以及软件发布后的运行表现这一整个过程。

## 3 · 助手 · 进度说明

`57692d4d-6f8c-5469-89aa-78740df708b6` · `assistant` · `commentary`

我找到了我们上次确定的两个关键约束：首先明确 API 后面的实现逻辑，为复杂的组件添加协作模型；工程规范和 TLA+ 可以分别维护，然后通过明确的映射关系将它们联系起来。这一次，我将按照这个思路来操作：在某个调度平台上，利用取消操作与结果提交之间的竞争条件，来测试整个工作流程是否能够检测出实施过程中的偏差。

## 4 · 助手 · 最终回答

`c703d10f-a3e2-52d2-9c2f-6390b17f9144` · `assistant` · `final`

我重新整理了我们之前就 TLA+、基于细化的实现方法、IronFleet、F*、PAL-CS、TlaLink、基于属性的测试、轨迹验证以及智能体这些主题进行的几轮讨论内容。

如果让我从零开始，为这样一个需要长期演进的、使用 C# / .NET 11 技术实现的**分布式基础设施平台**设计一套软件开发方法论，我会采用以下方法。

核心理念仍然与我们之前确立的原则保持一致：

> **自上而下的语义建模与逐步细化方法**
>
> 首先进行自上而下的语义建模，逐层细化设计，然后自下而上地验证实现过程，并持续收集能够证明设计正确性的证据。

然而这一次，我将进一步将这一理念应用到整个软件开发生命周期中，包括需求分析、架构设计、实现、测试、部署、运维以及后续的持续演化过程，并重新划分人类与人工智能之间的职责分工。

我的最终目标是：

**人类决定软件应该执行哪些功能、允许使用哪些架构，以及愿意承担哪些风险。而人工智能则负责完成设计、实现、验证和维护工作。可被机器执行的规范则用于约束人工智能的行为。**

---

### 1. 整体架构

首先，以下是整个情况的完整概述。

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

该图表包含三个方向。

- **自上而下的设计方法**：逐步添加实现细节。
- **自底向上验证**：证明或检查较低层次的功能是否满足较高层次的要求。
- **运行时反馈**：通过实际执行过程发现模型、需求及实现方式中存在的遗漏之处。

在整个系统中，TLA+ 是分布式行为语义学的核心，但它并不会承担所有的职责。

---

### 2. 首先，需要明确几项关键的设计原则

#### 2.1 双层规范体系

继续我们之前讨论过的结论，每一个有实际意义的组件都应该同时具备工程规范和行为规范。

| 维度 | 工程规范 | 行为规范 |
|---|---|---|
| 主要使用的语言 | Markdown、OpenAPI、Protobuf、C# | TLA+, 谓词逻辑 |
| 重点关注 | 如何调用 | “Invocation”指的是什么含义 |
| 数据结构 | 传输格式、数据传输对象（DTO）、模式 | 抽象状态 |
| 错误 | 错误代码、异常信息 | 在什么条件下允许出现故障 |
| 并发性 | 接口调用模式 | 允许使用哪些执行命令 |
| 一致性 | 文档说明 | 可检验的行为约束 |
| 验证 | 编译器、模式及契约测试 | 模型检查与细化 |

例如，一个作业平台可以提供以下功能：

```http
POST /jobs
POST /jobs/{id}:cancel
GET  /jobs/{id}
```

OpenAPI 能够非常清晰地表达这些 API 的工程结构。

然而，行为规范需要回答以下问题：

- 如果“取消”操作和“完成”操作同时发生，哪一个会优先执行呢？
- 在“取消”操作成功后，该作业还能继续执行多久呢？
- 如果客户端在请求超时后重新尝试，是否会创建第二个作业？
- 如果某个工作进程在失去联系后被重新安排了执行时间，那么当这个旧工作进程重新恢复连接时，会发生什么情况呢？
- GetJob 函数是否会被允许返回过时的状态数据？
- 已经完成的作业还能重新进入运行状态吗？
- 调度程序在重新启动后，是否会被允许丢弃那些已经被接受的作业？

这些正是基础设施平台最容易出现漏洞的地方。

**该工程规范定义了接口的具体功能；而行为规范则明确了该接口所能实现的功能效果。**

这两种方式是通过稳定的标识符、命名规范以及明确的映射关系联系在一起的。

我仍然不建议开发一种试图统一 OpenAPI、TLA+、C# 以及各种测试框架的语言。

---

#### 2.2 API 背后的行为才是最基本的建模单元

我认为我们上次在这个问题上的结论是正确的，应该予以保留。

首先明确一个组件的外部暴露行为，然后再考虑该组件需要哪些内部协作机制。

这里的 API 范围非常广泛，包括：

- REST API
- gRPC
- C# 接口
- 消息订阅与发布
- 持久化存储接口
- 被后台控制器检测到并进行了修改的资源
- 操作接口
- 内部协议

对于简单的组件来说，只需要接口和行为契约即可。

对于复杂的组件，应为其添加内部的组合模型。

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

这样就形成了一个递归结构。

**每一个复杂的组件本身都可以被视作一个更小的系统。**

这一过程会不断递归进行，直到最低层的组件足够简单，能够直接通过 C# 契约、标准算法验证以及基于属性的测试来进行处理。

---

#### 2.3 分别建模逻辑组件、进程与部署单元

这是我特别建议为您所描述的基础设施平台添加的一项原则。

假设我们正在开发一个分布式计算平台。

逻辑组件可能包括：

- 作业管理器
- 调度器
- 资源管理器
- 放置引擎
- 租赁管理器
- 工作进程管理器
- 产物管理器
- 协调工具
- 元数据仓库

然而，实际部署过程中可能仅会包含以下内容：

| 部署单元 | 包含的组件 |
|---|---|
| API 服务器 | 作业管理器、查询服务 |
| 控制平面 | 调度器、资源管理器、协调器 |
| 工作进程智能体 | 执行器、心跳机制与产物传输机制 |
| 元数据服务 | 元数据存储与事件持久化机制 |
| 网关 | 认证、路由机制 |

不要强迫每一个逻辑组件都成为独立的微服务。

我会保持三种相互关联的视角：

1. **语义架构**：系统所具有的行为边界。
2. **实现架构**：代码的组织方式、相互依赖关系以及调用机制。
3. **部署架构**：代码在哪些流程、节点以及故障域中运行。

相同的逻辑架构既可以支持单进程开发环境，也可以支持多进程生产环境，同时还能满足未来对部署架构进行进一步拆分的需求。

然而，一旦在各个进程之间引入了新的故障语义，就必须重新检查相关的行为模型。

---

### 3. 完整的开发生命周期

我建议将开发过程划分为十个阶段。

| 阶段 | 主要产物 | 核心验证 |
|---|---|---|
| L0 级别 | 人类意图与约束 | 人工确认 |
| L1 | 需求规格说明书 | 一致性与完整性分析 |
| L2 | 系统行为规范 | TLA+ 模型检查 |
| L3 | 逻辑架构 | 架构约束、职责完整性 |
| L4 | 组件契约 | 本地行为验证 |
| L5 | 组合与协议模型 | 细化处理、故障建模 |
| L6 | 实现设计 | 算法与细化处理 |
| L7 | C# 实现方式 | 编译、静态分析、局部证明 |
| L8 | 实现验证 | 自动化测试、轨迹验证 |
| L9 | 部署与运营 | 部署、运行时验证以及反馈机制 |

此处，L0 至 L9 代表设计层次，并不表示验证的严格程度，也不意味着必须采用瀑布式开发模式。后续添加的每个功能都可以独立地完成整个垂直开发流程。

---

### 4. L0–L1 阶段：人类需求与需求工程

#### 4.1 人类真正需要提供的东西

我认为，在人工智能时代，最重要的人类输入可以归纳为五大类。

| 输入内容 | 示例 |
|---|---|
| 功能意图 | 用户可以提交、取消和查询作业。 |
| 业务语义 | 重新提交相同的请求不得生成重复的作业。 |
| 架构约束 | 使用 C#、.NET 11、关系型数据库以及独立的工作进程来实现该功能。 |
| 质量属性 | 可用性、延迟、吞吐量、RPO、RTO |
| 风险决策 | 是否允许重复执行；是否允许出现短暂的不一致情况 |

最后一项尤为重要。

例如，某个人提出了这样的建议：

> 一个作业只能执行一次。

人工智能应该主动将这个问题分解为几个相互独立的小问题来进行分析。

- 作业记录是否只能创建一次？
- 在任何给定时间内，是否只能有一个有效的执行者存在？
- 物理计算过程是否只能启动一次？
- 最终结果是否只能发布一次？
- 外部系统所受到的副作用是否只会发生一次呢？
- 能否将因重试失败而产生的计算资源成本进行重复计算呢？

这些需求的实施成本和可行性存在显著差异。

在当前阶段，人工智能最宝贵的能力在于能够发现隐藏在需求中的分布式系统相关问题，并帮助人类针对那些真正会影响产品功能实现的决策进行选择。

---

#### 4.2 将需求转化为可追踪的规范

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

在这里，我要求人工智能针对每一个重要的需求生成相应的内容。

- 正常场景。
- 边界场景。
- 禁止的行为。
- 并发场景。
- 故障场景。
- 环境假设。
- 可接受的验收标准。

尤其是**负面需求**，也就是系统绝对不能做的事情。

此后许多基于 TLA+ 的不变量、属性测试以及故障测试都可以直接由此推导出来。

---

#### 4.3 根据不同的验证系统对需求进行分类处理

我认为，这一点现在比以往任何时候都更为重要。

并非所有的需求都必须经过 TLA+ 流程处理。

| 需求类别 | 首选验证方法 |
|---|---|
| 状态转换 | TLA+ |
| 分布式一致性 | TLA+ |
| 重试与幂等性 | TLA+, 基于模型的测试 |
| 活性与最终完成 | TLA+, 故障测试 |
| 算法的正确性 | 契约、SMT、PAL-CS、基于属性的测试 |
| 数据格式 | 模式、编译器与契约测试 |
| 架构约束 | Roslyn 分析器：架构测试 |
| 性能 | 基准测试、负载测试 |
| 容量 | 容量分析、仿真测试与压力测试 |
| 安全与权限设置 | 权限模型、策略测试与安全评审 |
| 可操作性 | 部署测试、恢复演练、运行时监控 |

最终，应该建立一份从需求到验证方法的对应关系表。

每一个重要的需求都必须能够回答以下问题：

> 我们该如何判断它是否满足了这些要求呢？

---

### 5. L2：系统级 TLA+ 行为建模

在这一步中，首先应将整个系统视为一个黑箱。

暂时忽略内部数据库、消息队列、调度器以及工作进程的具体实现细节。

以一个计算平台为例：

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

这是一个简化的行为示例片段。

系统级模型的主要职责包括：

##### 安全性

这些状态是系统永远无法进入的。

```tla
CancelledHasNoResult ==
    \A j \in JobIds :
        jobs[j] = "Cancelled"
            => results[j] = NoResult
```

##### 活性

在明确的环境与公平性假设条件下，该系统最终应当实现的目标是什么。

```tla
EventuallyTerminal ==
    \A j \in JobIds :
        (jobs[j] = "Queued")
            ~> (jobs[j] \in TerminalStates)
```

##### 时序约束

例如：

- 完成之后，它将无法再次进入运行状态。
- 在“取消”操作成功后，相关结果将无法被再次发布。
- 已被接受的作业不应无缘无故地消失。

##### 可观察语义

具体来说，需要明确以下几点：

- 一个 API 返回成功状态意味着什么。
- “请求超时”意味着什么。
- 当某项操作真正开始生效的时候。
- 哪些历史状态允许被读取操作进行观察。
- 并发操作被允许返回哪些结果。

对于那些可能会遇到超时或连接中断问题的接口，后续开发的改进模型需要能够区分请求的发起、实际生效的时间以及响应返回的时刻。

---

#### 我建议为模型本身添加测试

此前，我们更侧重于以下几个方面：

> 该模型是否满足不变量要求？

现在，我将同时关注以下几方面：

> 该模型以及其中的不变量是否真正能够表达人类的需求呢？

因为人工智能完全有能力生成一个自洽但错误的模型。

例如：

```tla
Next == FALSE
```

这样一来，许多安全性要求就很容易得到了满足。

因此，该模型需要接受以下检查。

| 检查 | 目的 |
|---|---|
| 可达性 | 重要的业务状态是否真的能够被达到 |
| 动作覆盖范围 | 是否每一个重要的操作都能顺利执行 |
| 有效验证依据 | 所需的场景是否具有有效的执行路径 |
| 负面验证依据 | 这些被禁止的场景是否确实已经被排除在外了 |
| 模型变异 | 在故意破坏模型之后，这些属性是否能够检测出这一问题？ |
| 假设评审 | 是否通过过于严格的假设条件来规避那些棘手的难题 |
| 活性检测 | 它是否会永久性地卡住 |

例如，故意取消对 `Complete` 中“运行”操作的检查，然后观察 `CancelledHasNoResult` 是否能够捕获到该错误。

**正式的规范也需要经过测试。**

一旦人工智能能够大规模地生成技术规范，这一点就显得尤为重要了。

---

### 6. L3–L5 阶段：架构分解、组件契约与协议细化

这是整个方法论的核心部分。

#### 6.1 根据外部语义推导出内部架构

在现有系统级语义的基础上，结合人类制定的架构约束，人工智能会执行组件分解操作。

每个组件都需要明确以下几点：

- 它拥有哪些州。
- 它提供了哪些外部可使用的操作功能。
- 它依赖于哪些组件。
- 哪些故障是允许发生的。
- 它承诺具备哪些特性。
- 哪些决策必须由该组件独自来完成？
- 哪些信息可以通过最终一致性机制进行传播呢？

例如：

| 组件 | 国家归属关系 | 核心职责 |
|---|---|---|
| 作业管理器 | 作业生命周期 | 作业状态转换 |
| 调度器 | 调度决策 | 调度决策 |
| 租赁管理器 | Lease，Epoch | 执行权限管理 |
| 工作进程 | 本地执行 | 作业的实际执行情况 |
| 结果管理器 | 最终发布的结果 | 结果可见性 |
| 协调工具 | 恢复进度 | 恢复与收敛 |

在这里，请特别关注**归属关系**这一要素。

大量分布式一致性问题源于多个组件都认为自己有权判定同一事实。

---

#### 6.2 每个组件都有自己的契约

例如，“租赁管理器”这一软件。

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

其相应的行为模型需要明确界定如下内容：

- “Acquire succeeding”意味着什么。
- 当两个工作进程发生竞争时，会出现哪些结果呢？
- Renew 功能是否能够使已到期的租赁协议恢复有效状态。
- 如何处理重复的发布请求。
- 当纪元更迭时。
- 一个旧的令牌是否仍然具有影响资源的权限。
- 在超时之后，调用方能够推断出什么信息来呢？

组件契约应尽可能详细地描述所有允许的行为，从而为实现过程中的优化留出空间。

在抽象规范中，不应过早地确定数据库表模式、锁机制的实现方式或调度算法。

---

#### 6.3 在组件之间采用假设-保证思维模式

对于大型系统而言，始终无法完整地获取所有组件的真实内部状态。

我要求组件契约中明确区分这些内容：

| 假设 | 保证 |
|---|---|
| 存储系统支持指定的原子条件更新操作。 | 对于同一版本，最多只有一次更新能够成功完成。 |
| 调用方需提供有效的作业标识符。 | 相同的请求键不会生成多个作业。 |
| 这些依赖关系最终会得到解决。 | 该系统最终恢复了对于积压作业的处理工作。 |
| 工作进程获得了有效的执行权限。 | 只有当前的时代才能提交结果。 |

然后在系统组装过程中进行检查：

**组件 A 所依赖的那些前提条件，实际上是由组件 B 还是由环境本身提供的呢？**

在这里也必须检查是否存在循环依赖关系。

例如，调度器假定工作进程最终会释放资源，而工作进程也假定调度器最终会通知它释放资源；这两种情况都可能导致双方互相等待。

局部契约的正确性并不必然意味着整体的正确性。

---

#### 6.4 组合模型能够有效解决真正的分布式问题

现在来介绍内部协作的相关内容。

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

组成模型应明确指出以下缺陷。

- 消息丢失
- 消息重复
- 消息重排序
- 进程崩溃
- 重新启动
- 网络分区
- 时钟偏移
- 租赁期限届满
- 部分故障
- 重试
- 已过期的读取操作
- 并发更新
- 存储故障转移
- 滚动升级

然而，默认情况下，并不需要在所有模型中都显示所有的故障信息。

相反，应根据组件契约及实际依赖关系来选择那些会影响正确性的故障维度。

---

### 7. 细化是整个工作流程的基石

这是我在工程实现过程中最不希望丢失的理念。

假设我们有如下情况：

- `SystemSpec`：抽象平台规范。
- `ProtocolSpec`：具体的分布式协议实现方案。
- `StorageSpec`，进一步增加了存储事务处理及消息持久化功能。

我们希望建立以下机制：

\[ StorageSpec \Rightarrow ProtocolSpec \Rightarrow SystemSpec \]

严格来说，每一层都需要有自己的状态映射机制。

例如：

\[ ProtocolSpec \Rightarrow SystemSpec[f] \]

其中，函数 \(f\) 将具体的状态转化为抽象的状态。

| 具体状态 | 抽象状态 |
|---|---|
| 作业仍在运行中，尚未被发送执行。 | 处于排队等待状态 |
| 租赁已分配，但工作进程尚未确定 | 根据外部契约的不同，这些任务可能处于排队状态，也可能正在执行中。 |
| 该工作进程正在执行计算操作。 | 运行中 |
| 结果已暂存，但尚未提交 | 运行中 |
| 取消事务已提交，但工作进程仍在运行中。 | 已取消 |
| 结果已正式确定 | 已完成 |

在具体的实现过程中，可能会存在数十种内部操作。

从外部抽象行为的角度来看，其中许多都属于**不会改变抽象状态的停顿步骤**。

正是在这里，细化对于工程实现而言显得尤为重要。具体的实现方式具有很大的灵活性，同时又必须遵循上层语义的约束。genui{"citation":{"ref":"turn460713571search12"}}

---

#### 我的最新建议是在关键边界上进行显式细化

没有必要机械地构建十层 TLA+ 结构。

对于一个典型的基础设施平台而言，我认为以下三层结构已经足以满足大多数复杂功能的需求。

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

简单的组件可以省略中间层。

尤其是那些较为复杂的共识协议、分布式事务机制以及资源归属关系协议，还可以进一步拆分细究。

对于每一次细化，我都会要求人工智能至少提供以下内容：

1. 状态映射。
2. 初始状态对应关系。
3. 每个具体操作所对应的抽象操作或错误处理方式。
4. 新增了环境相关假设。
5. 安全性保障关系。
6. 活性与公平性是否依然成立。
7. 验证工作已经完成，其边界范围也已确定。

特别是，要避免出现这样的情况：某个具体的实现方案通过无限次内部重试来满足安全性要求，但却始终无法完成相应的抽象操作。

---

### 8. L6：从协议模型过渡到实现设计

这一步骤在我们之前的讨论中一直是一个最大的分歧点。

在完成 TLA+ 建模之后，如果你直接询问 AI……

> 根据这个模型实现一个 C# 服务。

很容易忽略一些关键的语义要素。

现在，我更倾向于在两者之间添加一份明确的**实现设计规范**。

该文档应包含以下内容：

| 设计内容 | 需要回答的问题 |
|---|---|
| 表示方法 | 抽象状态是如何通过具体数据来表现的 |
| 原子性 | 哪些操作必须以原子性方式完成？ |
| 线性化点 | 某个操作究竟在什么具体时刻开始生效？ |
| 持久性 | 哪些状态必须被保留下来？ |
| 并发性 | 如何协调多个调用 |
| 恢复 | 系统崩溃后，数据恢复是如何进行的 |
| 错误映射 | 低级错误如何与外部语义相对应 |
| 副作用 | 外部副作用是如何产生以及如何被消除重复的 |
| 可观测性 | 如何准确观察状态转换的发生 |

例如，结果提交环节。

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

##### 映射关系

| TLA+ | 实现方案 |
|---|---|
| `jobs[j]` | `Jobs.Status` |
| `currentEpoch[j]` | `Jobs.Epoch` |
| `results[j]` | `Jobs.ResultId` |
| `Complete` | 事务中的条件更新 |
| 操作已生效 | 提交成功 |
| 防护检查未通过 | 更新后的行数为 0 |

现在已经可以非常清楚地验证，由人工智能生成的代码是否符合原始设计要求了。

还有另一个关键细节需要注意。

如果结果先被写入 Blob Storage，然后再更新数据库，那么：

- 上传“Blob”文件本身也可以被视为一个内部处理步骤。
- 数据库事务的提交决定了结果何时才能正式被看到。
- 未提交的区块是那些尚未被标记为需要垃圾回收的对象。
- 外部阅读者无法绕过结果发布记录进行阅读。
- 如果在数据库提交之前用户就已经观察到了该数据块，那么上述的细化映射关系可能就不成立。

**真正需要精心设计的，往往是那些存在于抽象模型与外部副作用之间的边界。**

---

### 9. L7：优化 C# 架构以支持 AI 验证工作

我会主动推动生产系统采用那种更易于建模、测试和验证的实现架构。

#### 9.1 函数式核心与命令式外壳

尽可能从输入/输出数据中提取决策逻辑。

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

执行层负责以下任务：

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

实际的实现仍然需要处理冲突、重试、幂等性以及不可预测的交易提交结果等问题。

这种设计所带来的好处包括：

- 状态被明确地表述了出来。
- 决策逻辑可以独立进行测试。
- 便于进行基于属性的测试。
- 易于进行模型差异测试。
- 本地算法是可以被正式证明其正确性的。
- 很容易插入时间值和随机输入数据。
- 当人工智能修改局部逻辑时，更容易控制爆炸范围。

重要的是，最终的提交操作在存储层仍然需要并发控制机制来保证数据的正确性。纯粹的功能式编程方法本身无法解决分布式竞争条件问题。

---

#### 9.2 明确表达非确定性

平台的核心逻辑应避免直接依赖于以下内容：

```csharp
DateTime.UtcNow
Guid.NewGuid()
Random.Shared
Task.Delay(...)
```

应使用可替换的时间源、随机数生成器以及调度机制。

.NET 内置的 `TimeProvider` 与 `FakeTimeProvider` 相结合，已经能够非常有效地处理与时间相关的确定性测试任务。genui{"citation":{"ref":"turn352242764search0"}}

这直接为后续的确定性仿真测试提供了基础。

---

#### 9.3 将架构约束转化为可执行的规则

例如：

- 领域项目不得依赖于数据库驱动程序。
- 调度算法不得直接调用网络接口。
- 禁止绕过仓库来修改受保护的状态。
- 关键路径必须使用指定的时间来源。
- 所有的作业状态转换都必须通过指定的入口点进行。
- 任何特定的外部副作用都必须通过提交机制来处理。

可以通过以下方式查看这些内容：

- Roslyn 分析器
- 可空引用类型
- 架构依赖关系测试
- 源代码生成器
- 将编译器警告视为错误
- CI 静态分析

应尽可能将人类在建筑设计中面临的各种约束转化为机器能够检测的规则。

否则，在经过数百轮长期的人工智能维护之后，如果仍然依赖 AGENTS.md 文件中规定的文本格式规范，就很难保证系统架构不会发生偏离。

---

### 10. TlaLink、PAL-CS、F*和 Z3 适用于哪些场景

经过这几轮讨论后，我目前选择的工具已经比较明确了。

| 工具 | 定位策略 | 在系统中的重要性 |
|---|---|---|
| TLA+ | 分布式行为规范 | 核心部分 |
| TLC | 有限状态模型检查 | 核心部分 |
| TLAPS | 高风险模型的演绎证明方法 | 按需提供 |
| 阿帕拉契亚 | 符号化有界模型检查 | 互补的 |
| TlaLink | 将模型、源代码与验证证据关联起来 | 优先采用 |
| PAL-CS | 本地 C# 实现验证代码 | 逐步引入 |
| F* / 脉冲 | 深度算法及其实现验证 | 特殊场景 |
| Z3 | SMT 求解、属性验证、反例构造 | 基础能力 |
| Dafny | 独立的的高价值算法验证 | 可选 |
| Roslyn | C# 语义分析与架构规则 | 核心部分 |

#### 10.1 TlaLink 的重要性已经超过了我们最初讨论它时的预期

我又仔细看了一遍当前的 [Microsoft TlaLink](https://github.com/microsoft/tlalink)。

它现在已经很符合我们的目标，包括以下几方面。

- 使用 Roslyn ID 定位 C# 声明。
- 检查形式化模型与源代码之间的对应关系。
- 检查某些源代码的结构约束条件。
- 在支持的场景中，通过对带有测量功能的执行结果进行验证来检验模型的正确性。
- 跟踪由于代码、模型或工具版本变更而导致的验证证据失效情况。
- 支持 TLA+、PlusCal、P 以及 Dafny 等形式化工具。genui{"citation":{"refs":["turn996439388view0","turn365596280view0"]}}

这意味着我们之前设想的规范集成框架中有一部分可以直接被重新使用。

我现在会优先考虑在现有基础上进行扩展，而不是从头开始构建一个完整的代码到模型的映射系统。

然而，它仍然无法自动证明某个任意的 C# 程序确实实现了其对应的 TLA+ 规范。

---

#### 10.2 PAL-CS 处理高价值实现证明的最后一环

我对 PAL-CS 仍然抱有乐观的态度。

它特别适用于：

- 状态转换函数。
- 资源分配算法。
- 配额计算。
- 区间运算与集合运算。
- 调度优先级的计算方法。
- 数据结构的不变量。
- 版本号及版本校验。
- 序列化中的边界处理算法。

然而，最新的官方 PAL-CS 文档仍明确将其定位为一种实验性工具；验证结果仅适用于生成的 Pulse 契约及其依赖关系假设，而对于所有受支持的 C# 程序，目前尚未建立起能够保证语义保留性的验证机制。genui{"citation":{"ref":"turn365596280view0"}}

因此，我不会让整个生产项目都依赖于 PAL-CS 来进行构建。

我会将证明的重点放在 C# 中那些经过精心设计、依赖性较低且能够独立验证的子集上。

---

#### 10.3 尚未彻底解决的问题

理想情况下，我们希望实现以下目标：

\[ CSharpImplementation \Rightarrow ConcreteTLA \Rightarrow AbstractTLA \Rightarrow Requirements \]

目前，最困难的部分依然存在。

\[ CSharpImplementation \Rightarrow ConcreteTLA \]

尤其是涉及以下方面：

- CLR 执行语义。
- async/await.
- 事务隔离性。
- 例外情况。
- 实时输入/输出操作。
- 外部服务。
- 系统崩溃。
- 数据库驱动程序。
- 网络重试机制。

我的工程实践方法如下：

**对于那些能够被验证的部分，应当进行验证；对于剩余的部分，应通过多种独立的验证机制不断缩小其正确性上的疑虑；同时，也要明确标示出哪些内容仍然属于可信的假设。**

不要让整个软件工程工作因为一个尚未成熟、通用性强的端到端验证工具链而陷入等待状态。

---

### 11. L8：为人工智能时代重新设计测试系统

我认为，这部分才是最值得投入工程资源的领域。

对于那些基于传统人工智能技术来编写代码以及根据这些代码生成单元测试的系统来说，生成一套完全自洽却又同时违背需求规格的实现代码与测试套件，其实是件非常容易的事。

因此，我会建立多个独立的测试来源。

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

| 测试类型 | 检测到的主要问题 | 推荐的工具或方法 |
|---|---|---|
| 单元测试 | 本地实现错误 | MSTest |
| 契约测试 | 契约约定偏差 | 模式、契约测试 |
| 基于属性的测试 | 边界条件与输入组合 | CsCheck、FsCheck |
| 状态测试 | 多步骤状态转换错误 | CsCheck：自定义状态机 |
| 基于模型的测试 | 实际实现与模型存在差异 | TLC：测试适配层 |
| 差异测试 | 算法结果错误 | 参考判定器 |
| 变形测试 | 那些缺乏精确预期值的算法 | 财产关系 |
| 变异测试 | 缺乏故障检测功能的测试 | Stryker.NET |
| 并发测试 | 线程竞争与异步竞态条件 | Coyote：受控调度系统 |
| 仿真测试 | 分布式故障组合 | 自定义确定性仿真 |
| 执行轨迹验证 | 实际执行结果与规范要求不符 | TlaLink，TLC |
| 集成测试 | 实际依赖关系中的行为差异 | 测试容器等 |
| 性能测试 | 性能退化 | BenchmarkDotNet、负载测试 |
| 弹性测试 | 故障恢复相关问题 | 故障注入 |
| 升级测试 | 旧版本与新版本之间的不兼容性问题 | 多版本集群测试 |

对于 .NET 11 项目，我会优先选择使用 Microsoft.TestingPlatform 作为统一的测试执行入口点，同时将 MSTest 作为标准的测试框架。而 CsCheck 和 Stryker.NET 这类工具则分别承担它们各自的验证职责。在项目启动阶段，必须确定具体的软件版本，并对这些版本进行兼容性测试。genui{"citation":{"refs":["turn466604054search0","turn636763160search0","turn224137086search0","turn609603988search0"]}}

其中有四项功能，我认为在基础设施平台建设中应该被优先考虑。

---

### 12. 四种最重要的高级测试功能

#### 12.1 基于模型的测试

根据 TLA+ 的状态图或模型执行结果生成测试用例，以此来驱动实际的 C# 实现过程。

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

通过适配器将其翻译成：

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

然后检查实际状态是否满足该模型所允许的行为表现。

在这一方向上，针对分布式系统的模型检查引导测试已经具备了相应的研究与实践基础，例如 Mocket 这一工具。genui{"citation":{"ref":"turn635179887search16"}}

有两点需要注意：

- 抽象操作并不一定对应于某个可以直接调用的生产环境 API。
- 非确定性模型不应要求实现过程必须选择某一条唯一的有效路径。

因此，需要一个测试适配层来将可控输入、内部调度过程以及可观察的结果区分开来。

---

#### 12.2 判定器测试

对于那些采用了复杂算法的基础设施平台来说，这种方法确实非常值得采用。

假设调度器实现了一种经过高度优化的资源分配算法。

生产环境实施：

- 优先队列。
- 索引。
- 增量更新。
- 并发性。
- 缓存技术。

判定器可以使用的参考资源：

- 完整扫描结果。
- 枚举。
- 简单的集合运算。
- 小规模约束求解。
- Z3。

例如：

```csharp
var actual = optimizedScheduler.Place(request, cluster);
var expected = referenceScheduler.Place(request, cluster);

AssertEquivalent(actual, expected);
```

如果存在多个正确答案，请检查：

```csharp
AssertFeasible(actual);
AssertRespectsQuota(actual);
AssertNoCapacityViolation(actual);
```

只有当这些需求确实能够保证产生最优解时，才有必要将其与最优解进行比较。

**在人工智能时代，一个非常重要的变化在于：我们现在有能力承担为同一复杂算法长期维护两种不同实现方案的成本。**

人们追求简洁性、清晰性以及易于验证的特性。

另一种则注重生产性能。

这两种系统应尽可能独立设计，避免使用相同的、存在缺陷的算法核心。

---

#### 12.3 执行轨迹验证

这是 TLA+ 与实际生产代码之间的一座非常重要的桥梁。

基于模型的测试的发展方向是：

\[ Model \rightarrow Implementation \]

跟踪验证的方向是：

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

将实际执行过程映射到模型的状态与动作上，然后判断是否存在能够合理解释该执行过程的有效模型解释。

相关研究已经证明了如何使用 TLA+ 来验证分布式程序的实际执行轨迹。genui{"citation":{"ref":"turn492093722academia2"}}

对于分布式平台，我特别要求进行记录工作。

- 操作编号
- 实体 ID
- 请求 ID
- 时代
- 版本
- 因果关系
- 提交结果
- 逻辑状态转换
- 模型/构建版本

不要仅根据来自不同机器的墙钟时间戳来进行排序。

尝试利用事务版本、因果关系以及操作调用间隔来重建有效的偏序执行序列。

此外，跟踪验证应能够区分以下情况：

- 有效
- 无效
- 无法得出明确结论

如果关键日志缺失且无法确定其去向，应返回“无法确定”这一结果。

有限的执行轨迹也无法直接证明所有未来的执行行为都满足活性要求。

---

#### 12.4 确定性仿真测试

**如果我只能在一个大型基础设施平台上选择除 TLA+ 之外的另一种高级基础设施进行投资，我会选择这个。**

我们需要能够在单个进程中运行多个真实的 C# 组件实例，并对其进行控制。

- 时间。
- 网络。
- 磁盘行为。
- 消息交付。
- 故障。
- 重新启动。
- 随机数。
- 调度顺序。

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

理想情况下，任何故障都应该能够通过以下方式被可靠地重现：

```text
Seed + Scenario + Schedule + Build
```

一开始，没有必要开发一个完全符合 FoundationDB 标准的模拟器。

你可以按顺序添加它们：

1. 可控时间。
2. 可控网络。
3. 可控制的故障。
4. 可控的持久化机制。
5. 可控的调度机制。
6. 自动生成反例以缩小搜索范围。
7. 与 TLA+ 跟踪验证器的集成。

Coyote 可以作为某些并发调度测试的候选版本，但我不会基于“它必须与所有 .NET 11 应用程序代码兼容”这一假设来构建完整的平台仿真功能。

---

### 13. 规范集成框架应如何进行设计

经过重新考虑，我现在认为这个框架应该成为整个人工智能开发系统所共享的公共基础设施。

然而，它仍然需要保持轻量级的特性。

它的核心在于管理不同规范、实现方式与证据之间的关系。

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

这是一种建议使用的项目级描述格式，它可以通过将部分手写配置信息与自动检测得到的结果结合起来来生成。

TlaLink 目前已经能够完成的对源代码映射关系的维护以及相关的验证证据，无需在此处进行重复操作。

#### 13.2 最终会形成一种关系图结构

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

这张图表能够解答许多以往需要人工才能解决的问题。

- 哪段代码实现了这一需求？
- 哪些行为规范会因这个方法的变化而受到影响？
- 哪些 TLA+ 操作目前还没有相应的实现方案？
- 哪些契约没有规定相应的行为规范？
- 哪些属性完全没有对应的测试用例呢？
- 哪些验证证据已经失效了呢？
- 更改数据库隔离级别会影响到哪些协议相关约定？
- 哪些生产问题没有相应的回归测试？

#### 13.3 我不会优先开发统一的规范领域专用语言（DSL）

我会优先开发以下四项功能：

| 功能 | 角色 |
|---|---|
| 发现 | 自动发现 API、模型、源代码及测试用例 |
| 映射关系 | 保持跨语言语义上的对应关系 |
| 影响分析 | 计算这些变更所造成的影响范围 |
| 证据管理 | 管理验证结果及失效条件 |

测试用例生成、反例转换以及智能体接口等功能可以后续添加。

该框架甚至不一定需要独立的数据库。第一个版本完全可以依赖仓库中的声明性文件、Roslyn 分析结果，以及 CI 生成的 JSON 索引来运行。

---

### 14. AI 智能体如何分工

我不建议采用这样的方法：让一组智能体自由讨论，然后再投票决定某件事是否正确。

在这里，更合适的做法是明确划分职责、生成独立的产物，并利用机器进行验证。

| 智能体角色 | 责任 | 主要输入信息 | 主要输出成果 |
|---|---|---|---|
| 需求智能体 | 消除歧义，找出遗漏之处 | 人类需求 | 需求 |
| 架构智能体 | 系统分解 | 需求与架构约束 | 架构、ADR |
| 规范智能体 | 行为建模 | 需求、接口 | TLA+ |
| 验证智能体 | 寻找反例，对细化内容进行验证 | 技术规范 | 性质与证明 |
| 实现智能体 | 生产环境实施 | 最终确定的设计方案 | C# |
| 测试智能体 | 独立生成测试用例 | 需求、规格说明 | 测试与判定器 |
| 合规性审核员 | 检查规范偏差情况 | 规范、代码与证据 | 调查结果 |
| 可靠性智能体 | 部署、恢复与故障测试 | 系统架构 | 部署、仿真 |
| 维护智能体 | 分析生产过程中出现的问题 | 跟踪记录、事件记录 | 回归测试场景及相应的修复措施 |

这些属于逻辑上的角色划分，并没有必要同时运行九个模型实例。

对于简单的任务，同一个模型完全可以在多个阶段中被用来进行处理。

在以下地方应保持关键元素的独立性：

##### 1. 与实现无关的测试设计

智能体首先读取需求文档和规格说明，从而生成验收标准、属性以及判定器。

在看到具体的生产实现方案之前，应尽可能完成核心测试设计的编写工作。

##### 2. 实现过程不能自行降低规范要求

如果智能体发现某项规范难以实现，应提交相关申请。

- 具体的矛盾。
- 反例。
- 性能成本或架构成本。
- 其他提案。

它绝不能为了使测试通过而悄悄修改那些不变量。

##### 3. 智能体在评审时应直接检查语义内容

例如：

> JOB-017 要求在取消操作成功后，不得发布任何结果。当前的实现方式是先发送取消操作成功的响应，然后再异步地将状态更新为已取消；在某些执行路径中，旧的工作进程可能在响应返回之后仍然成功提交了结果。

这种评审的价值远高于普通的代码格式检查。

##### 4. 机器验证结果具有优先性

- 编译器检测到了类型错误。
- TLC 找到了反例。
- 判定器发现结果存在不一致性。
- 仿真实验能够重现这些故障现象。
- SMT 求解器会找出那些违反契约规定的输入项。

上述结果不能通过智能体之间的共识来予以更改。

---

### 15. 整体 CI/CD 的设计思路

我会采用分层验证的方式，以避免在每次提交时都运行所有模型及大规模故障模拟。

| 阶段 | 执行内容 | 建议的初始预算 |
|---|---|---:|
| 本地 | 编译、分析工具及本地单元测试 | 30 秒 |
| 提交前检查 | 映射、格式化以及快速的属性测试 | 1 到 2 分钟 |
| 拉取请求 | 受影响的契约、集成方案及有界仿真模型 | 5 到 15 分钟 |
| 合并 | 组件间测试、回归反例、实际存储环境 | 15 至 30 分钟 |
| 每日夜间 | 大型模型、变异机制与大规模随机模拟 | 1 至 6 小时 |
| 每周 | 深部断层探测、产能评估及长时间运行测试 | 每天花费数小时的时间 |
| 发布 | 升级、回滚、恢复操作以及相应的基线数据 | 按照发布规模来划分 |
| 生产环境 | 不变量监控器与采样轨迹验证技术 | 持续进行的 |

上述时间仅为工程目标，实际执行过程中可根据实际成本情况进行调整。

最重要的是，根据上述映射关系，确定受影响的作用域范围。

例如：

修改 Placement 算法：

- 重新运行算法属性测试。
- 重新运行判定器。
- 重新运行资源分配模型。
- 重新运行性能测试。
- 重新运行与调度相关的模拟实验。

修改租赁到期相关规则：

- 重新运行租赁模型。
- 重新运行调度器组合模型。
- 重新运行工作进程的重新连接测试。
- 重新运行已取消的测试与提交测试结果的竞争。
- 重新运行故障模拟实验。
- 验证与旧版本工作进程的兼容性。

当影响分析无法确定作用域时，应扩大验证范围。

---

### 16. 验证强度需要明确的分级机制

在这里，我建议继续沿用我们之前提到的 L0–L5 分类方法，但将其名称改为 V0–V5，以避免与生命周期阶段的概念产生混淆。

| 等级 | 验证强度 | 主要证据 |
|---|---|---|
| V0 版本 | 文档编写规范 | 评审 |
| V1 版本 | 结构验证 | 编译、模式、分析器 |
| V2 版本 | 行为测试 | 单元测试、集成测试和验收测试 |
| V3 版本 | 系统化测试 | PBT、判定器、仿真技术 |
| V4 版本 | 正式模型与实现符合性检查 | 模型检查、细化与轨迹验证 |
| V5 版本 | 演绎证明 | 使用 TLAPS、PAL-CS、F* 等工具进行范围限定证明 |

对于整个基础设施平台，可以采用如下这样的默认策略：

| 模块 | 推荐目标 |
|---|---|
| 数据传输对象、配置文件解析 | V1–V2 版本 |
| 普通的 CRUD 操作 | V2 版本 |
| API 的幂等性 | V3–V4 版本 |
| 缓存一致性 | V3–V4 版本 |
| 调度算法 | V3：关键算法；V5：重要算法 |
| 资源配额 | V4：关键计算环节；V5：后续步骤。 |
| 租赁、时代、围栏 | V4–V5 版本 |
| 分布式状态机 | V4 版本 |
| 故障恢复协议 | V4 版本 |
| 核心共识协议 | V4–V5 版本 |

这里的各项指标都属于管理目标；性质不同的证据不能简单地被视为可以相互替代。

例如，即使某个状态转换函数获得了 V5 级别的验证证明，它仍然无法取代那些涉及数据库和网络环境的集成测试。

最终报告还应当具体记录以下内容：

- 哪一项性质得到了证明。
- 哪种模型经过了有界性检验？
- 哪些执行版本经过了测试？
- 哪些依赖关系仍然属于假设性质？

---

### 17. L9：部署、生产环境与长期发展

我发现，许多采用形式化方法进行的软件开发提案，在代码实现和测试完成之后就戛然而止了。

对于基础设施平台而言，这样的措施还不够。

#### 17.1 部署本身也是一种分布式协议

在生产环境中，以下各项可能同时存在：

```text
Control Plane V2
Worker V1
Worker V2
Database Schema V2
Persisted Messages V1
```

因此，我们必须考虑以下几点：

- 旧协议与新协议之间的兼容性。
- 旧版与新版数据库模式。
- 旧版本消息的回放功能。
- 现有的租赁协议。
- 部分升级。
- 部分回滚操作。
- 数据迁移过程中出现了中断。
- 功能标志的组合使用方式。
- 旧配置与新配置的共存。

对于那些重要的协议而言，滚动升级应当直接被纳入 TLA+ 模型中。

例如，允许以下情况：

```tla
UpgradeNode(n)
DowngradeNode(n)
MigrateRecord(j)
ReplayOldMessage(m)
```

然后重新检查那些原始的不变量。

---

#### 17.2 生产环境中的持续验证

并非所有的 TLA+ 属性都适合进行在线检测。

我会将它们分为以下几类：

| 类型 | 检查方法 |
|---|---|
| 单状态转换 | 运行时断言 |
| 数据库局部不变量 | 约束条件与条件性更新 |
| 跨记录一致性 | 背景扫描 |
| 跨服务行为 | 执行轨迹验证 |
| 最终完成需求 | 进度监控器、服务等级目标（SLO） |
| 故障恢复能力 | 定期演练 |

例如：

- 已被取消的作业无法生成已发布的结果。
- 同一资源不能同时存在多个有效的责任主体。
- 分配的资源不得超过约定的容量上限。
- 作业在没有正当理由的情况下，不能长时间停留在中间状态。

那些耗时且成本较高的检查可以在离线环境下执行。

对于那些对安全性具有关键影响的局部约束条件，应尽可能在提交流程中直接阻止任何违反这些约束的状态被提交。

---

#### 17.3 必须将事故反馈到规范体系

每一个真正的漏洞都应该让系统更难以再次犯同样的错误。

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

例如，有用户报告称作业被重复执行了。

人工智能首先需要确定的是：

1. 这些需求是否禁止重复的物理执行操作？
2. 该模型是否满足了这一需求？
3. 该模型是否忽略了工作进程的恢复机制？
4. 该实现是否绕过了年代检查机制？
5. 存储行为是否违反了模型假设？
6. 为什么现有的测试未能发现这个问题呢？
7. 我们该如何为这种执行方式建立一种永久性的回归测试机制呢？

从长远来看，这些实际应用中的反例将成为整个工程工作中极其宝贵的财富。

---

### 18. 推荐的仓库结构

我会优先采用单仓库管理模式，以便统一管理平台的相关语义规范、工程实现细节以及验证证据。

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

对于规模较大的项目，可以将某个组件的模型、测试代码及实现代码放在该组件的目录中，这样有助于降低人工智能获取相关信息的成本。

完整的验证报告、大量的仿真日志以及临时生成的状态图被保存在 CI 产物中，而仓库则负责保存可复现的输入数据、长期使用的反例以及必要的基线数据。

---

### 19. 在未来添加新功能时，人工智能究竟是如何工作的

假设有人提出了一个需求：

> 支持作业抢占。高优先级的作业可以抢占低优先级的作业，而低优先级的作业也可以被重新安排执行时间。

该人工智能应能够自主完成以下工作流程。

| 步骤 | 具体实施工作 |
|---|---|
| 1 | 搜索现有的作业、调度计划、资源配置以及租赁相关规范 |
| 2 | 确定与现有需求之间的冲突之处 |
| 3 | 需要明确的是，抢占机制是否会导致已取得的进展丢失，或者导致程序被重复执行。 |
| 4 | 修改外部作业行为规范 |
| 5 | 添加抢占动作及相关属性 |
| 6 | 检查作业状态机以及资源容量的不变量是否满足要求 |
| 7 | 修改契约、工作进程及相关租赁契约 |
| 8 | 在“抢占”机制与“完成”、“取消”、“崩溃”这些操作之间进行的竞争 |
| 9 | 验证细化关系 |
| 10 | 设计时需考虑数据的持久性及数据恢复机制 |
| 11 | 独立生成验收测试用例、属性测试用例以及判定器。 |
| 12 | 生成可运行的 C# 代码 |
| 13 | 运行模型测试和真实数据库测试 |
| 14 | 运行工作进程的断开连接、重启以及抢占模拟测试 |
| 15 | 检查较旧的工作进程是否能够安全地共存 |
| 16 | 更新监控机制、部署策略以及运行手册 |
| 17 | 提交修改内容以及证据正确性总结 |

在正常情况下，人类只需要参与以下环节：

- 关于抢占机制的产品语义决策。
- 重大的架构变更。
- 性能与可靠性之间存在无法满足的权衡关系。
- 尚未解决的高风险问题。

其他部分应尽可能由人工智能实现自主闭环处理。

---

### 20. 最终交付物应该包含哪些内容

我希望将来，当人工智能提交代码合并请求时，除了提供代码差异对比信息外，还能附带一份类似以下的报告。

以下内容仅用于说明目的。

##### 功能——作业抢占

| 验证 | 结果 |
|---|---|
| 需求 | 增加了 7 项，修改了 3 项。 |
| 架构约束 | 已通过 |
| TLA+ 安全性 | 已通过验证，有限模型 |
| TLA+ 活性检测机制 | 通过，满足了规定的公平性要求 |
| 细化 | 通过，指定的模型实例符合要求。 |
| 属性测试 | 100,000 个用例通过 |
| 差异测试 | 20,000 个案例已通过审核 |
| 仿真 | 10,000 个种子已经通过测试。 |
| 执行轨迹验证 | 8,000 个有效数据，0 个无效数据，2 个结果不确定的数据 |
| 变异测试 | 92% |
| 升级兼容性 | V1/V2 版本已通过测试。 |
| 性能退化 | P99 +1.8% |

##### 其余假设

- 数据清单储满足了规定的事务隔离语义要求。
- 这些工作进程最终能够重新建立连接。
- 外部结果存储满足了既定的可见性需求。

##### 剩余风险

- 由于缺少提交事件，因此无法确定这两条执行轨迹的具体情况。
- 对于节点数量无限的情况，目前尚未完成演绎证明。
- 在极端的网络分割环境下，系统的恢复延迟尚未得到充分测量。

**像这样的报告，才真正符合我在人工智能时代所认为的“完成标准的定义”。**

---

### 21. 如果现在开始构建，我会怎样安排优先级

我不建议在项目初期投入半年时间来构建完善的正式基础设施。

我会选择一个真实存在且足够复杂的作业相关功能来进行分析，比如作业提交、调度、取消、重试以及结果发布等功能。

然后分阶段进行构建。

| 阶段 | 构建内容 | 优先级 |
|---|---|---|
| 第一阶段 | 需求 ID、双层规范、TLA+、TLC、C#、属性测试 | P0 |
| 第二阶段 | TlaLink、映射工具、架构分析工具以及 CI | P0 |
| 第三阶段 | 参考判定器、状态机测试以及真实存储环境测试方法。 | P0 |
| 第四阶段 | 轨迹验证、确定性时间模拟及故障仿真 | P1 |
| 第五阶段 | 自动影响分析、反例缩减、基于模型的测试生成 | P1 |
| 第六阶段 | 滚动升级，生产环境中的跟踪验证 | P1 |
| 第 7 阶段 | PAL-CS、TLAPS：针对关键算法的演绎证明方法 | P2 |
| 第 8 阶段 | 更深入的跨语言细化自动化处理 | 长期研究 |

---

### 22. 我今天最终选择的技术方案

如果我现在要建立这个平台，我会按照以下方式来设计它。

| 领域 | 最终建议 |
|---|---|
| 开发语言 | C# / .NET 11 |
| 仓库 | 单一代码库 |
| 需求 | Markdown + 结构化元数据 |
| 架构 | ADR 与可执行的架构约束 |
| API | OpenAPI / Protobuf |
| 行为规范 | TLA+ |
| 模型检查 | TLC，按需提供的阿帕拉契服务 |
| 形式化证明 | 根据需求提供 TLAPS 和 PAL-CS 工程文档。 |
| 规范集成 | TlaLink + 轻量级的自定义扩展功能 |
| 静态分析 | Roslyn 分析器 |
| 测试平台 | Microsoft.Testing_platform |
| 单元测试 | MSTest |
| 属性测试 | 主要是 CsCheck |
| 变异测试 | Stryker.NET |
| 算法验证 | 判定器 + Z3 |
| 并发测试 | 进行受控调度，对 Coyote 进行评估 |
| 分布式测试 | 自定义确定性模拟器 |
| 符合性 | 基于模型的测试与路径验证 |
| 可观测性 | OpenTelemetry 与语义状态转换事件 |
| AI 工作流程 | 根据职责进行分工，通过验证结果来推动工作进展 |

---

### 最后，这套体系中哪些方面值得长期投入

经过我们前几轮的讨论，我目前的判断是：对于未来的人工智能软件工程而言，有五项最为重要的长期发展要素。

1. **经人类确认的需求及架构决策。**
2. **可被机器验证的行为规范。**
3. **规范与实际实现之间的语义对应关系。**
4. **具备独立判断实现正确性的验证基础设施。**
5. **长期积累下来的反例、故障场景以及正确性证据。**

生产代码当然仍然很重要，但在人工智能能够以低成本重写大量代码的前提下，上述各项资产的相对价值将会持续上升。

或许有那么一天，在保留外部接口、行为规范、验证系统以及现有的反例的基础上，我们可以让新一代人工智能重新实现整个调度器或存储引擎，然后通过原有的验证系统对其进行检测。

这也是我认为整个提案中最具价值的长期目标。

**让软件的语义、正确性需求以及验证能力具有比任何一代具体实现都更长的生命周期。**

## 5 · 用户 · 提问

`04177807-d15f-4750-838d-92e44720bd23` · `user`

我们应该如何对人工智能进行约束与引导？哪些内容应该通过目录结构及嵌套的 AGENTS.md 文件来处理，哪些应该由技能来完成，哪些适合使用确定性工具来处理，哪些可以通过钩子来实现，又有哪些应该通过由 Pull Request 触发的 CI 检查来处理呢……

## 6 · 助手 · 进度说明

`7d462105-a87a-57a3-ae7c-82a33dc949bc` · `assistant` · `commentary`

首先，我会验证 Codex 和 Copilot CLI 在实际中是否支持嵌套指令、技能以及钩子功能，然后利用之前提到的任务取消示例来说明各种约束属于哪一层、它们是如何被执行的，以及在某些情况发生失误时，谁会承担补救责任。

## 7 · 助手 · 最终回答

`9a09e9e8-9c75-5ff8-b220-8851a753db17` · `assistant` · `final`

我认为，这个问题实际上正是前面所提到的软件开发方法论的另一半内容。

我们在上一轮中解决的问题是：

> 如何定义软件的正确性，以及如何验证软件实现是否满足这些需求。

在这一轮中，我们需要解决的问题是：

> 如何构建一种工程环境，使得智能体能够在长期、多轮次、多模型以及多人协作的环境中，依然能够依据这种方法论稳定地开发软件。

这属于**智能体开发工程**的范畴。

我的总体设计原则是：

**应尽量减少对人工智能自觉遵守规则的依赖；将那些能够通过强制手段确保得到遵守的约束条件纳入工程基础设施中，让人工智能的推理能力专注于那些确实需要人类判断的领域。**

---

### 1. 整体约束体系

我会采用以下八种机制。

| 机制 | 核心职责 | 可靠性 | 环境成本 |
|---|---|---|---|
| 仓库结构 | 让正确的开发方式自然而然地得以实现 | 中高 | 极低 |
| AGENTS.md | 告诉人工智能它应该遵循哪些原则 | 中等 | 始终处于加载状态 |
| 技能 | 告诉人工智能具体任务应该如何完成 | 中等 | 按需提供 |
| 确定性工具 | 以确定性方式执行并检查规则 | 高级 | 极低 |
| 智能体钩子 | 在适当的时候自动进行干预 | 取决于宿主 | 低 |
| Git 钩子 | 在本地提交之前进行快速检查 | 可绕过的 | 无 |
| CI/分支规则 | 实施工程质量检查机制 | 高级 | 无 |
| 人工智能评审员/人工评审 | 检查语义、意图以及那些尚未被正式规范的问题。 | 这取决于判断的质量。 | 独立的 |

此外，还存在一种较低层次的机制：

**权限 / 沙箱环境 / 认证信息**，这些因素决定了人工智能实际能够执行哪些操作。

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

**同样的检查可以在多个阶段被触发，但检查逻辑只需实现一次即可。**

例如，TLA+ 验证：

- AGENTS.md 会告知智能体何时需要执行验证操作。
- 这种技能教会了人工智能如何设计模型以及如何分析反例。
- 确定性工具用于执行 TLC 操作。
- 在修改模型后，钩子会自动触发快速检查。
- CI 会在合并之前执行所有必要的检查。

不要在五个不同的地方保存五套不同的规格文档。

---

### 2. 如何决定某条规则应放置在哪里

我建议使用以下的决策流程。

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

以下是一些具体的例子。

| 规则 | 最佳实现方案 |
|---|---|
| 领域范围不应依赖于数据库。 | 项目参考约束条件 + 分析工具 + CI |
| 禁止直接调用 `DateTime.UtcNow` | Roslyn 分析器 |
| 在修改 API 时，应考虑行为语义方面的因素。 | AGENTS.md + 技能 |
| 如何建立 TLA+ 细化映射关系 | 技能 |
| 每个被管理的 API 都必须具备行为规范。 | 确定性工具 + CI |
| TLA+ 模型必须通过 TLC 测试。 | CLI + CI |
| 如何分析 TLC 反例 | 技能 |
| 在修改了关键协议之后，人工智能系统应立即进行验证。 | 钩子 |
| 切勿让人工智能悄悄破坏这些不变量。 | 差异检查 + 审核人 + 必须获得批准 |
| 禁止直接将代码推送到主分支。 | 分支规则 |
| 人工智能系统绝不得访问生产环境中的数据库。 | 凭据 / 身份与访问管理（IAM）/ 沙箱 |
| 这种架构是否适合企业未来五年的发展需求 | 智能体+ 人类 |
| 测试是否真正体现了这些需求 | 独立审核员 + 变异测试 |
| 所有更改都必须按照规定的格式进行编排。 | 格式化工具与 CI |
| 如何设计确定性仿真测试 | 技能 |
| 是否存在已经过期的验证证据 | 确定性工具 + CI |

---

### 3. 仓库结构：隐性约束的第一层

经过重新考虑，我打算对上一轮建议的目录结构进行一些较为重大的调整。

上一轮的分类方式更倾向于按照技术资产类型来进行组织。

```text
specs/
src/
tests/
verification/
```

对于大规模的自主人工智能开发，我现在更倾向于**首先按照语义组件来进行组织，然后再在每个组件内部按照技术资产来进行分类**。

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

#### 3.2 为什么要这样设计

当人工智能需要修改调度程序时，它可以直接在相邻的目录中查找相关文件。

- 调度器的需求。
- 调度器接口。
- 调度器 TLA+ 模型。
- 调度器的设计决策。
- Scheduler 的 C# 实现版本。
- 调度器测试。
- 调度器的验证证据及对应关系。

这样一来，人工智能在搜索相关内容时错过相关文件的概率就会大大降低。

跨组件协议被单独存放在 `protocols/` 目录中，这样就可以避免强制要求它们归属于某个特定的组件。

物理进程入口被放置在 `hosts/` 目录中，这样就能继续保持逻辑组件与部署单元之间的独立性。

#### 3.3 组件边界本身应当具备可执行性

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

确定性工具用于执行比较操作。

- 声明的依赖关系。
- 实际的 `.csproj` 文件引用内容。
- 由 Roslyn 解析得到的符号依赖关系。
- 实际的 API 及其行为模型。
- 组件验证需求。

因此，这种目录结构既可用于人工智能上下文的检索，也可用于架构方面的检查。

---

### 4. AGENTS.md 文件中应该包含哪些内容

我认为，AGENTS.md 文件应该被放置在如下位置：

**那些在当前作用域内长期有效、且值得让人工智能在每项任务中都了解的指导原则。**

不要将其写成一本软件工程教科书。

#### 4.1 根目录的 AGENTS.md

根目录主要负责六项功能。

1. 系统开发理念。
2. 仓库导航。
3. 各种规范之间的权限关系。
4. 任务分类与技能匹配机制。
5. 人工智能决策权限。
6. 完成标准。

我会采用类似下面的写法。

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

在这里，`./eng` 就是我建议构建的统一工程入口点，其具体构建方式将在后面详细说明。

注意这里并没有提到哪些内容：

- TLA+ 语法教程。
- C# 编码标准的完整汇编。
- 如何使用 CsCheck。
- 如何配置 PostgreSQL。
- 针对每种测试类型所制定的详细操作步骤。
- 所有架构决策的完整内容。

这些信息应该可以根据需求随时被检索出来。

---

#### 4.2 嵌套的 AGENTS.md

Nested AGENTS.md 文件应当体现局部知识的特点。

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

不同的智能体在加载嵌套的 AGENTS.md 文件时采用的方式各不相同。

我刚刚重新查阅了官方文档：

- 在启动时，Codex 会从项目根目录开始，沿着路径加载相应的指令文件。那些位于当前工作目录附近的指令文件会具有更高的优先级，同时这些指令文件的总大小也是有限制的。genui{"citation":{"ref":"turn795483999view0"}}
- Copilot CLI 还能检测到其所操作的文件路径中存在的嵌套指令文件，并支持匹配名为 `*.instructions.md` 的文件。genui{"citation":{"ref":"turn159704508view0"}}

这意味着，当从仓库根目录启动一个智能体并让它去编辑深层次的子目录时，你不能假设所有的客户端都会自动加载相同的本地配置文件。

因此，我还打算进一步进行如下构建工作：

```bash
./eng context components/Leases
```

它能够以确定的方式发现并返回相应的结果：

- 所有相关的 AGENTS.md 文件。
- 当前的组件描述符。
- 当前组件的行为规范。
- 重要的架构决策。
- 相关的跨组件协议。
- 适用的验证政策。

这样一来，它在未来就能更好地与 Codex、Copilot CLI 以及其他 Code 智能体兼容。

---

#### 4.4 AGENTS.md 文件长度建议

这些是我提出的工程预算建议，并非客户规定的限制条件。

| 文件 | 推荐规模 |
|---|---:|
| 根目录的 AGENTS.md | 600 至 1,500 个令牌 |
| 顶层目录 AGENTS.md | 300 至 800 个令牌 |
| 组件 AGENTS.md | 200 至 600 个令牌 |
| 每个任务都会预先加载相应的项目说明文件 | 尽可能保留大约 3,000 个令牌。 |

对于那些不需要特殊知识的组件来说，没有必要专门为它们创建 AGENTS.md 文件来保证格式上的统一性。

---

### 5. 技能中应该包含哪些内容

技能最适用于掌握完成特定任务所需的**领域知识、工作流程步骤以及判断方法**。

Codex 的技能采用了渐进式加载机制：在初次匹配时，主要依据名称和描述进行判断；只有在实际被使用时，才会加载完整内容。目前，Copilot CLI 和 Codex 都支持仓库级别的 `.agents/skills` 目录。genui{"citation":{"refs":["turn697918137view0","turn639924097search0"]}}

因此，核心技能可以被构建为可供多个智能体共享的资源。

#### 5.1 我推荐的技能组合

| 技能 | 触发场景 | 核心职责 |
|---|---|---|
| `feature-development` | 新功能、行为变化 | 协调管理整个软件开发的生命周期过程 |
| `requirements-analysis` | 新的需求、模糊的需求 | 发现遗漏之处与冲突之处 |
| `architecture-design` | 新的组件、架构上的调整 | 职责、归属关系及相互依赖性 |
| `tla-modeling` | 新的协议规范，状态机的变更 | 建模、属性定义以及故障假设的设定 |
| `refinement` | 从抽象到具体的设计变更 | 映射、细化与验证 |
| `component-implementation` | 在现有契约的框架下编写实施代码 | C# 工程实践 |
| `verification-design` | 设计验证方案 | 测试判定器、基于属性的测试（PBT）、覆盖策略 |
| `simulation-testing` | 分布式并发与故障处理 | 仿真、故障注入 |
| `counterexample-analysis` | 验证失败 | 针对反例进行剖析与解释 |
| `specification-review` | 独立评审 | 规范与实现之间的一致性 |
| `incident-analysis` | 生产事故 | 回放、修复问题、检测回归现象 |
| `release-validation` | 版本发布与升级 | 兼容性、恢复能力与部署方式 |

没有必要为每个组件都开发单独的技能。

例如，Scheduler 与 Lease Manager 可以共享 `tla-modeling` 模型，而具体的差异则由各组件的自身规范以及 AGENTS.md 文件来规定。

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

该技能负责引导人工智能的判断过程。

以下工作应当交由确定性工具来完成：

- 查找 TLC。
- 下载并保存这些工具的版本信息。
- 生成命令行参数。
- 调用 Java。
- 检查退出码。
- 提取反例。
- 计算模型输入哈希值。
- 生成验证结果。
- 正在检查是否已运行了所需的模型配置。
- 判断验证结果是否已经失效。

没有必要每次都针对这项工作耗费人工智能推理资源。

---

#### 5.3 一项编排技能与多项专业技能

我建议将 `feature-development` 设计为负责协调工作的技能。

其内部工作流程逻辑如下：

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

不要强迫每一个小任务都必须经过完整的工作流程。

例如：

| 任务 | 应遵循的工作流程 |
|---|---|
| 修正拼写错误 | 格式检查与文档审核 |
| 重构内部数据结构 | 实现测试 + 回归测试 + 性能测试 |
| 优化调度算法 | 判定器+ 性能相关模型检查 |
| 修改租赁协议的相关条款 | 需求 + 模型 + 细化 + 故障仿真 |
| 修改跨区域一致性协议 | 完整的工作流程 |

该技能能够自行选择任务执行路径，但最终需要执行哪些检查步骤，应由确定性策略及变更影响分析来决定。

---

### 6. 确定性工具：我认为最值得投入资源的领域

如果由我来分配开发这套 AI 工程基础设施的预算，我会优先考虑构建一个统一的工程 CLI。

我们暂时将其称为 `eng` 吧。

我建议使用 C# / .NET 来实现它，并同时提供适用于 Windows 和 Linux 系统的入口程序。

人工智能只需要记住少数几个稳定的命令，而底层的工具则可以随意更换。

#### 6.1 推荐的命令系统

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

该 CLI 还可以进一步实现以下功能：

- `dotnet build`
- `dotnet test`
- Roslyn
- TLC
- TLAPS
- TlaLink
- Stryker.NET
- CsCheck
- 确定性仿真框架
- 模式验证
- 架构检查

人工智能无需了解底层工具在安装、配置及调用方式上的所有差异。

---

#### 6.2 三个最重要的命令

##### `eng context`

解决了人工智能不知道应该阅读什么内容这一问题。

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

解决了人工智能无法判断哪些地方会受到某种变化影响的问题。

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

解决了人工智能不知道应该运行哪些测试的问题。

该工具会根据影响分析的结果自动安排验证工作。

当依赖关系信息不足或无法被可靠地分析时，该系统会自动扩大验证作用域。

**实际上，这三种命令能够显著减轻智能体在存储项目相关知识时所需承担的内存负担。**

---

#### 6.3 诊断信息应专门为人工智能技术而设计

普通的检查工具通常只会返回以下结果：

```text
Verification failed.
```

对于人工智能而言，这种输出方式效率非常低下。

我希望所有的自定义检查都能支持生成结构化的诊断信息。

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

这种工具的作用类似于一种贯穿整个人工智能软件开发生命周期的编译器诊断机制。

它既能检测错误，又能引导人工智能自主完成修复工作。

---

### 7. 钩子应该具备哪些功能

在这里，我们需要区分两种类型的钩子：

- 智能体生命周期钩子。
- Git 钩子。

这两种工具具有不同的用途。

#### 7.1 智能体钩子

目前，Codex 支持诸如 `SessionStart`、`PreToolUse`、`PostToolUse` 和 `Stop` 之类的生命周期事件。Copilot 也提供了工具执行前后的钩子功能，并在某些情况下支持预先拒绝调用请求的机制。具体的事件及行为会因宿主的不同而有所差异。genui{"citation":{"refs":["turn377145595view0","turn370952026search0"]}}

我会按照以下方式来分配它们。

| 钩子 | 推荐行为 |
|---|---|
| SessionStart | 检查工作区、工具版本、当前的变更情况以及现有的故障问题。 |
| UserPromptSubmit | 可选地指定任务类别及相关背景信息。 |
| PreToolUse | 对高风险操作进行快速拦截或提醒 |
| PostToolUse | 检测修改作用域，更新受影响的组件 |
| PreCompact | 保存必要的任务状态及未解决的问题 |
| PostCompact | 恢复任务摘要、约束条件以及验证状态 |
| SubagentStop | 收集子任务的产物及验证结果 |
| 停止 | 检查当前的变更是否需要提供验证证据。 |

当某个宿主缺少相应的事件处理程序时，可以通过相同的 CLI 在其他时间点执行该操作。

---

#### 7.2 SessionStart 钩子

我让它执行一个非常简单的命令即可：

```bash
./eng agent start --json
```

输出结果如下：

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

因此，即使发生以下情况：

- 一个新的智能体接替了它的位置。
- 上下文压缩。
- 模型切换。
- 在会话中断后重新启动。

人工智能也能迅速恢复所需的工程背景信息。

---

#### 7.3 PreToolUse 钩子

适用于快速、高效地进行信号拦截。

例如：

- 在修改已获批的需求时发出提醒。
- 在修改受保护的 TLA+ 属性时发出提醒。
- 在修改 CI 验证策略时发出提醒。
- 在直接编辑自动生成的文件时发出提醒。
- 检查它是否即将执行与当前任务无关的高风险操作。

然而，真正的权限控制边界不应仅仅依赖于钩子来实现。

例如，官方的 Codex 文档明确指出，当某些 `PreToolUse` 钩子出现错误、超时或返回格式错误的响应时，工具调用仍可能继续进行。genui{"citation":{"ref":"turn377145595view0"}}

因此：

| 限制条件 | 可靠的实现方式 |
|---|---|
| 无法访问生产环境 | 请勿提供用于生产环境的凭证信息。 |
| 无法修改主分支 | 分支规则 |
| 无法直接进行部署 | 部署环境保护 |
| 不能单方面批准规格变更。 | 独立的审批权限 |
| 无法修改质量检查标准。 | 受保护的 CI 配置及外部策略 |

钩子的作用在于及早发现错误，从而避免不必要的重复工作。

权限系统负责实现真正的访问控制功能。

---

#### 7.4 PostToolUse 钩子

在这里，我一定会非常谨慎地控制执行成本。

建议：

| 已进行修改 | 钩子行为 |
|---|---|
| 修改 `.cs` 文件 | 更新受影响的组件，查看诊断信息 |
| 修改 `.tla` 文件 | 语法检查与参考资料核对 |
| 修改 OpenAPI 文档 | 模式检查 |
| 修改 `.csproj` 文件 | 更新依赖关系图 |
| 修改 `component.yaml` 文件 | 检查描述符文件 |
| 修改架构策略 | 将相关验证证据标记为失效状态 |
| 修改需求 | 受影响的模型及验收标准 |

每当有一个 C# 文件被修改时，都不必运行整个解决方案中的所有测试用例。

并且，在每次编辑 TLA+ 时，都不要进行耗时数十分钟的完整 TLC 检查。

推荐实践：

- 去抖动处理。
- 增量缓存。
- 背景调查。
- 合并连续的修改操作。
- 仅反馈新的诊断信息。

---

#### 7.5 Stop 钩子

“停止钩子”非常适合用于拦截那些过早宣布任务已完成的情况。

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

在宿主的支持下，它可以要求智能体继续完成那些尚未完成的验证操作。

然而，必须避免使用无限循环。

如果测试环境不可用、某个工具存在缺陷，或者继续重试也无法获得新的信息，那么就应该允许报告那些明显未完成的项目。

此外，Stop Hook 本身并不适合单独用于进行判断：

- 这些需求是否合理。
- 一个新的设计是否真正正确。
- 业务语义是否符合用户的期望。

这些仍然需要人工智能或人类的判断力来处理。

---

### 8. Git 钩子应该具备哪些功能

Git 钩子的主要作用就是缩短反馈周期。

#### 提交前检查

建议控制在十秒以内完成：

- 格式编排。
- 文件结构与命名规则。
- 基本模式验证。
- 轻量级架构检查。
- 明显的映射错误。
- 生成文件的格式一致性。

#### 推送前检查

重量可能会稍重一些：

- 受影响项目的清单。
- 快速的单元测试。
- 受影响的属性测试。
- 快速模型检查。
- 契约兼容性检测。

Git 钩子可以被忽略，因此它们无法作为确保合并操作正确性的唯一保证。

无论是人类开发人员还是 AI 智能体，他们都应使用完全相同的工程检查逻辑。

---

### 9. PR 触发的 CI 应该具备哪些功能

CI 是整个系统中最重要的约束边界。

我会将这些检查项划分为几个组件组。

#### 9.1 必须执行的检查项

| 检查 | 内容已审核完毕 |
|---|---|
| `policy-integrity` | 验证策略、工具配置以及所需检查内容的完整性 |
| `requirements` | 需求引用情况、链接的完整性 |
| `architecture` | 项目引用关系、层次结构、归属关系以及依赖关系 |
| `contracts` | API 模式与兼容性 |
| `specification` | TLA+ 语法与模型检查 |
| `refinement` | 受影响的细化关系 |
| `conformance` | 模型到实现的映射关系追踪 |
| `build` | C# 编译过程与分析工具 |
| `tests` | 单元测试、集成测试、基于属性的测试（PBT） |
| `simulation` | 必需的分布式仿真技术 |
| `evidence` | 验证覆盖范围、证据的完整性及有效性 |

根据 GitHub 规则集，可以配置必要的状态检查与代码责任主体评审，从而使这些检查与审批成为合并请求的必备条件。genui{"citation":{"ref":"turn831259888view0"}}

针对你的使用场景，我会设计一个会持续执行的汇总检查机制：

```text
engineering-gate
```

它根据当前 Pull Request 的可靠影响分析结果来判断所有所需的任务是否确实已经完成。

这样可以避免某些路径过滤器或条件执行机制导致本应执行的检查被跳过。

如果使用合并队列，也需要记录 `merge_group` 事件。genui{"citation":{"ref":"turn606961661search0"}}

---

#### 9.2 CI 必须阻止 AI 通过削弱验证来完成任务

这是整个系统中一个极其关键的环节。

例如，为了修复一个失败的测试用例，人工智能可能会采取以下措施：

- 删除这些测试用例。
- 放宽断言的条件。
- 删除 TLA+ 不变量。
- 缩小模型状态空间的规模。
- 加强对环境因素的考量。
- 添加 `[Ignore]`。
- 禁用分析器。
- 降低突变需求的门槛。
- 修改 CI 设置，使某些任务不再被执行。
- 修改映射关系以规避现有的约束条件。

这些修改有时确实具有合理性，因此不能被彻底禁止。

然而，它们应当被归类为一种独立的变更类型。

| 更改 | 处理政策 |
|---|---|
| 添加不变量 | 常规验证 |
| 删除不变量 | 触发器规格评审 |
| 修改不变量 | 与已批准的语义进行对比 |
| 缩小作用域范围 | 标记验证强度的变化 |
| 删除测试用例 | 检查需求覆盖范围的变化 |
| 添加测试跳过项 | 需要说明 |
| 修改验证策略 | 受保护的独立审批流程 |
| 修改 CI 工作流程 | 受保护的独立审批流程 |
| 修改经过人工确认的需求 | 显式语义变更评审 |

以下是一个非常重要的实现细节：

**你不能仅仅依靠提交给系统的验证规则来判断该拉取请求是否符合这些验证规则。**

核心门控机制、所需的检查集以及验证规则应当由可靠的基线系统或独立的受保护工程基础设施来提供。

否则，人工智能就可以同时修改答案和评分标准了。

---

### 10. 人工智能评审者具体应承担哪些职责

AI 审核工具仍然具有很高的价值，但我不会让它们在那些工具已经能够准确判断的事情上耗费大量的计算资源。

#### 10.1 无需 AI 评审者重复检查的内容

- 缩进格式。
- 文件命名规则。
- C# 语法。
- 关于可空值的警告。
- 分析器已经强制执行的架构规则。
- 确定性模式验证。
- 现有的工具已经能够完全满足对这些内容进行映射的需求。

#### 10.2 值得 AI 评审者深入检查的内容

| 审核人 | 评审重点 |
|---|---|
| 需求审核员 | 是否对人类的需求产生了误解 |
| 规范审核员 | 该模型是否遗漏了某些重要的行为特征？ |
| 细化审核员 | 抽象状态映射是否合理 |
| 实施审核员 | 实际的原子性及副作用是否与模型中所描述的情况一致 |
| 测试审核员 | 这些测试是否与实现代码共享了错误的假设 |
| 架构评审员 | 新的设计是否会破坏长期的架构规划 |
| 可靠性审查员 | 是否遗漏了与生产故障及升级相关的场景 |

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

这类问题正是我希望规范合规性评审者能够发现的。

编译器、普通的单元测试，甚至局部的 TLA+ 模型也可能无法捕捉到这种跨层假设错误。

对于那些重要的问题，我会要求评审者尽可能提供详尽的信息。

- 相应需求。
- 相应的属性。
- 具体的代码位置。
- 可行的反例执行方案。
- 建议采用的验证方法。

AI 评审的结果可能会引发进一步的检查或审批流程；我不建议仅将模型的主观评分作为合并代码的唯一依据。

---

### 11. 通过一个完整的示例来说明各种机制是如何协同工作的

假设有人提出了这样的建议：

> 添加“租约续期”功能，使工作进程能够续签租约；而已失去执行权限的工作进程则无法使用旧令牌来获取新的执行权限。

整个系统的运作方式应该就是这样。

| 步骤 | 责任机制 | 行为特性 |
|---|---|---|
| 1 | 根目录的 AGENTS.md | 应被视为一种行为语义上的变化 |
| 2 | `feature-development` 技能 | 协调开发工作流程 |
| 3 | `eng context` | 查找租赁服务、调度程序以及工作进程的规格说明 |
| 4 | 嵌套的 AGENTS.md | 提供关于 Epoch 和 Fencing 的本地化知识 |
| 5 | `requirements-analysis` 技能 | 明确“续期”与“到期”之间的区别及其相关语义。 |
| 6 | `tla-modeling` 技能 | 添加“续订”操作及相关属性 |
| 7 | PostToolUse 钩子 | 快速查看 TLA+ 文件 |
| 8 | `eng model check` | 执行 TLC 操作 |
| 9 | `refinement` 技能 | 明确持久化更新的机制以及纪元映射的关系 |
| 10 | `verification-design` 技能 | 设计独立的验收测试和性能测试 |
| 11 | 技能实现能力 | 实现 C# 编程语言 |
| 12 | Roslyn 分析器 | 检查依赖关系及时间源约束条件 |
| 13 | `eng simulate` | 模拟过期、断开连接以及重新分配的情况 |
| 14 | Stop 钩子 | 查找缺失的验证项 |
| 15 | Git 钩子 | 快速提交检查 |
| 16 | PR CI | 在干净的环境中重新进行验证 |
| 17 | AI 审核工具 | 评审续签是否能够使原有的租赁协议重新生效 |
| 18 | 分支规则 | 执行必要的检查与审批流程 |

如果 AI 在第一轮中忘记了运行 `eng simulate` 命令：

- 停止后，钩子还有机会抓住它。
- 在推送之前进行检查，就有机会发现这些问题。
- PR CI 必须能够检测到它。

如果人工智能甚至都没有意识到自己需要为这些旧“令牌”建立模型的话……

- 技能有机会引导它的发展方向。
- 组件 AGENTS.md 文件可用于提供提醒功能。
- 独立评审者有机会发现这些问题。
- 现有的模型属性禁止使用旧令牌，而那些反例进一步构成了额外的约束。

只有这样，系统才能具备足够的稳定性。

---

### 12. 还需补充一项常被忽视的机制，即验证证据失效

人工智能经常遇到的一个问题是：

> 我已经运行了这些测试。

但之后它又会修改代码。

因此，你不能仅仅记录某项任务曾经被完成过一次而已。

你应该准确记录哪些输入情况适用于该结果。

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

每当相关输入发生变化时，相应的验证证据应自动失效。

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

这样吧：

- 这些钩子能够及时告知人工智能哪些验证需要重新执行。
- 人工智能并不需要每次都重新运行整个项目。
- CI 可以判断这些证据是否仍然具有适用性。
- 在智能体切换后，任务状态也可以被恢复。

在这里，我们可以直接利用之前提到的 TlaLink 中已有的部分证据管理功能。

---

### 13. 如何避免 AGENTS.md 和技能不断膨胀

我建议建立一种持续改进的机制。

每当观察到人工智能犯了错误时，请按以下顺序考虑相应的应对措施。

| 优先级 | 处理方法 |
|---|---|
| 1 | 修改 API 或类型设计，以消除出现错误的可能性。 |
| 2 | 增加确定性检查 |
| 3 | 添加回归测试或模型属性 |
| 4 | 添加一个能够自动触发检查的钩子 |
| 5 | 优化该技能的工作流程 |
| 6 | 只有在万不得已的情况下，才考虑添加 AGENTS.md 规则。 |

例如，人工智能系统经常会忘记将 `CancellationToken` 传递给异步操作。

在 AGENTS.md 文件中，没有必要反复强调这一点。

首先应优先检查现有的分析器是否能够处理该问题，或者直接编写自己的 Roslyn 分析器。

或者，例如，人工智能会通过过于严格的公平性假设，导致 TLA+ 中的活性判定结果始终为“成立”。

这类问题很难通过纯粹的确定性方法来做出判断，因此更适合采用以下处理方式：

- 更新 `tla-modeling` 技能。
- 新增公平性假设变更检测功能。
- 更新规范评审人员的评审需求。

**当某条规则需要反复依赖提示才能生效时，通常说明该工程基础设施还存在改进的空间。**

---

### 14. 如果实际构建这套系统，我会按什么顺序投入资源

| 优先级 | 构建内容 | 价值 |
|---|---|---|
| P0 | 组件化的目录结构 | 确定明确的上下文边界 |
| P0 | 简洁的组件与智能体结构.md | 统一工作原则 |
| P0 | `eng context` | 自动检索相关背景信息 |
| P0 | `eng verify` | 统一的验证入口点 |
| P0 | Roslyn 分析器与架构检查功能 | 消除那些反复出现的低级错误 |
| P0 | 必需的 CI 规则与分支管理规范 | 设立强制性的审查环节 |
| P0 | 核心技能 | 提供专门的工作流程 |
| P1 | `eng impact` | 降低验证成本并减少遗漏现象 |
| P1 | TlaLink 集成 | 链接相关规范、代码以及证据 |
| P1 | 停止使用/启用 PostToolUse 钩子 | 尽早发现遗漏之处 |
| P1 | 规范符合性审核员 | 捕捉跨层语义偏差 |
| P1 | 验证证据缓存与失效处理机制 | 支持长期自主发展 |
| P2 | 自动反例缩减与测试生成技术 | 提升自主修复能力 |
| P2 | 完整的 MCP 与智能体集成方案 | 在多个客户端中重复使用 |
| P2 | 高级多智能体协同调度机制 | 进一步提高吞吐量 |

在第一个版本中，只需要六项核心技能即可。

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

如果我将整个系统归纳为一个责任分配表，那么我会这样定义它：

| 机制 | 它应回答的问题 |
|---|---|
| **仓库结构** | 相关的知识和代码在哪里？ |
| **AGENTS.md** | 在这里工作时，有哪些必要了解的事项呢？ |
| **技能** | 这类任务应该如何以专业的方式完成呢？ |
| **确定性工具** | 如何准确执行并进行评判？ |
| **钩子** | 在什么情况下应该自动触发提醒或检查功能？ |
| **CI** | 哪些条件未满足时会导致合并操作无法进行？ |
| **权限设置** | 哪些操作从根本上来说是不被允许的？ |
| **AI 审核工具** | 哪些语义错误目前还无法通过机械验证来检测出来呢？ |
| **人类** | 我们真正想要的是什么？又愿意承担哪些风险呢？ |

从长远来看，我希望这个工程系统能够发展到这样的状态：

即使底层的智能体明天被替换掉——从 Codex 更换为 Copilot CLI，或者甚至更换为你自己基于 ACP 开发的智能体——整个软件开发方法依然有效。

只需要对智能体的技能发现机制、技能加载功能、钩子以及工具调用接口进行相应的调整即可。

需求、TLA+ 模型、架构规则、测试系统、验证工具、反例以及 CI 流程这些元素都被反复重复使用。

**归根结底，软件开发过程本身应当成为一个可执行、可验证且能够持续演进的软件系统。**
