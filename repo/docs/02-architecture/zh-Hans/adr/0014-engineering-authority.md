# ADR-0014 — 在 eng 中集中统一工程政策的解读工作

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../adr/0014-engineering-authority.md) · [术语表](../../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## 状态

已采纳

维护者于 2026-12-18 接受了上述 [职责划分](#human-inputs)。本决策旨在明确方向，而非主张迁移工作已完成或认可特定命令的拼写形式。

## 适用范围

仓库、`eng` 组件、原生工具适配层及调用方。本方案未选定新的物理布局。

## 资料来源

<a name="human-inputs"></a>

### 人工输入

智能体对 2026-12-18 工程 CLI 评审的总结：维护者同意采用原生工具统一工程 CLI，以支持原生环境下的工作。其要求对功能漂移进行系统性审查并设计 CLI，而非移植现有脚本。如需重命名则予以允许，但重命名本身并非最终目的。

### 先前的决策与约束

[ADR-0004](0004-package-eng-as-a-dotnet-tool.md) 保留受控的 C# .NET 工具；[ADR-0010](0010-evolve-the-catalog-and-eng-together.md) 将读取操作绑定至检出目录；[ADR-0012](0012-review-verification-changes-independently.md) 保持审批独立；[ADR-0013](0013-separate-joint-contracts-from-groups.md) 将参与权与归属权分离。在脚本编写确有必要时，保留 [单一脚本约定](../../../01-governance/zh-Hans/repository-checks.md#repository-scripts)。

### 智能体的提议与研究

智能体提出的提议包括模块化 CLI、最小化启动流程以及分阶段替换方案。[责任审计](../../../06-acceptance/zh-Hans/verification/engineering-boundaries.md) 对比实际调用情况并区分故障类型。接口名称与模块命名属于设计决策。

## 背景

入口点限制旨在防止出现另一个运行器，而非在现有运行器之后引入第二个责任主体解析器。即使某个测试套件来自未被任何责任主体识别为测试套件的目录，该测试用例仍可能通过验证。

## 决策驱动因素

确保作用域或裁决结果含义唯一，从干净的检出目录开始工作，保留原生发现机制，并使故障原因对智能体和人人都可解释。

## 考虑过的方案

- 继续扩展 Python CLI：本地成本低，但每种新的责任主体类型都需要两名读者达成一致。
- 将所有工具放入 `eng` 目录：此举虽减少了部分交接环节，但会导致原生发现机制重复，增加启动成本，并使自我修复变得困难。
- 将政策、裁决与执行分离：这需要在边界处提供明确的证据，但能使每项职责具备可测试性和可替换性。

<a name="decision"></a>

## 决策

仓库拥有自身的政策及验收标准。受这些政策约束的 `eng` 组件是解释这些政策的决策目标。主机触发并保留证据；引导程序选择或构建匹配的可执行文件；原生工具提供观测结果。这些角色中的任何一项均无法独立授予更广泛的通过或批准权限。

在独立的消费者契约证明需要新增组件之前，应维持单一 CLI 及内部模块。切勿在过渡阶段的 Python 接口中增加新的工程命令，而应通过 [可观测的等效性实现](../engineering-platform.md#cutover) 逐步替换单一功能。

## 后果

现有脚本入口点在过渡期间保持可用。在采用阶段，CI 驱动器拥有运行裁决权。[当前的评估边界](../../../05-design/zh-Hans/assessment.md) 将其分配给 `eng assess`。替换方案不得依赖于仅由替换方案自身构建的 `eng`。为兼容安装环境与调用方，保留名称 `eng`。

## 确认

[PLATFORM-001](../../../06-acceptance/zh-Hans/engineering-platform.md#platform-001) 需要检查脚本表面代码、触发评审的条件以及经过验证的消费者对象的归属关系。在现有命令中开展评审，以检测是否存在隐含的政策规则、重复的规则设置或覆盖范围不足的情况。同时，需要测试错误归属关系导致的异常情况以及构建失败的场景，而不仅仅是验证命令能否正常执行。

## 相关工件

[CLI 架构](../../../../../scopes/eng/docs/02-architecture/zh-Hans/platform.md)、[执行契约](../../../../../scopes/eng/docs/04-contracts/zh-Hans/execution.md) 与 [决策约束](../../../01-governance/zh-Hans/document-governance.md#constraints-for-accepted-decisions)。

## 替代关系

无前继亦无后继。最初的两命令作用域属于首次交付范围，并非对新用例的永久禁令。打包、标识、检出目录及独立评审决策持续有效。
