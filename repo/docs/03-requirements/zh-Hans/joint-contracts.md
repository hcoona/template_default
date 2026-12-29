# 联合契约

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../joint-contracts.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

依据 · [维护者的修改与后续回复](../../02-architecture/zh-Hans/adr/0013-separate-joint-contracts-from-groups.md#human-inputs)。

## JOINT-001

联合契约仅包含共享保证及其支持文档、规范、验证与测试。它必须引用至少两个彼此独立且唯一确定的已注册组件。任何缺失、歧义或重复的参与者均不得通过。外部依赖可被记录，但不得替代任一已注册组件。

参与者即使被多个契约引用，仍保留其自身的责任主体、身份标识、所属项目及直接组件组（如有）。联合契约不得声明成员、包含其他责任主体、交付产品或作为主项目。仅其自身的测试用例及必要的测试辅助工具可在其直接的 `tests/` 树中拥有原生项目。

一个组件组必须至少包含一个直接组件。共享测试或参与者引用不能作为直接组件。组件组本身仍可无原生项目。参见 [成员资格](groups.md#group-001) 与 [区分性用例](../../06-acceptance/zh-Hans/joint-contracts.md#joint-001)。
