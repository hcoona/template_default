# Ruby 测试套件的执行过程

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../ruby.md) · 简体中文机器译本，请以原文为准。

依据 · [完整验证](../../../../../repo/docs/03-requirements/zh-Hans/ci.md#ci-001)、[注册](../../../../../repo/docs/03-requirements/zh-Hans/groups.md#group-005)以及[原生观测结果](../../../../../repo/docs/02-architecture/zh-Hans/engineering-platform.md#where-to-add-behavior)。

## ENG-016

对于每一个[受支持的 gem](../../04-contracts/zh-Hans/project-inspection.md#ruby-gems)，调用方必须能够确认当前的作业工具确实监督了在准备好的检出目录中运行的所选 RSpec 测试套件。该过程至多只能执行一次，且需要列出所使用的 Ruby 版本、Bundler 工具以及原生实现细节。在预执行阶段，所有测试用例都应被视为通过。执行结果应当提供独立的证据，而这些证据不应基于执行耗时、测试用例数量或 JSON 格式化后的状态来判定。

需要区分被拒绝的请求、不完整的观测结果以及执行失败的情况。同时要记录这两种情况的具体流程、终止原因、评估结果以及当前的参与情况。对于已知的失败案例及其产生的原因，也应当予以保留。在[评估](assessment.md#eng-013)环节，需要核对被评估对象的名称是否与声明的 ID 一致，锁定后的运行环境是否正确，以及其完整的工作内容及相应的验证依据是否齐全。该[契约](../../04-contracts/zh-Hans/ruby.md)规定了一种受限的实现方案，并非针对通用的 Ruby 解释器或任何发布标准。
