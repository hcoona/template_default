# Ruby 测试套件的执行过程

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../ruby.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

依据 · [完整验证](../../../../../repo/docs/03-requirements/zh-Hans/ci.md#ci-001)、[注册](../../../../../repo/docs/03-requirements/zh-Hans/groups.md#group-005)以及[原生观测结果](../../../../../repo/docs/02-architecture/zh-Hans/engineering-platform.md#where-to-add-behavior)。

## ENG-016

对于每一个 [受支持的 gem](../../04-contracts/zh-Hans/project-inspection.md#ruby-gems)，调用方必须能够确认当前作业工具已在准备好的检出目录中监督了所选的 RSpec 测试套件。该过程至多执行一次，且需使用所选的 Ruby 版本、Bundler 以及原生组件清单。预运行（dry run）可报告所有示例均通过。执行结果需提供独立的证据，而非依赖执行耗时、示例数量或仅凭 JSON 格式化器的状态。

区分被拒绝的执行指令、不完整的观测结果以及运行失败的情况。需同时考虑两条流、终止状态、结果及当前状态。保留已知失败案例及其缺失部分。在 [评估](assessment.md#eng-013) 阶段，需核对被评估 gem 的名称与声明的 ID 是否一致，锁定的运行时上下文是否正确，以及完整的工作流及其见证信息。[契约](../../04-contracts/zh-Hans/ruby.md) 定义的是一个有界实现规范，而非通用的 Ruby 解释器或发布关卡。
