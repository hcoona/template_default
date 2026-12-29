# 已验证的作用域

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../scopes.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

依据 · [单一工程权责](../../../../../repo/docs/02-architecture/zh-Hans/adr/0014-engineering-authority.md#decision)与[测试归属关系](../../../../../repo/docs/02-architecture/zh-Hans/adr/0005-keep-tests-with-their-owner.md#decision)。

## ENG-005

[项目总表验证](first-version.md#eng-002)的消费者需知晓哪些测试套件可为每个作用域提供证据，而无需重新实现成员关系、路径或身份规则。仅在明确请求且验证成功时，方可提供同一次检查所得的[已验证作用域视图](../../04-contracts/zh-Hans/scopes.md)。部分项目枚举列表无法生成看似完整的清单。若无此选项，应保持原有的查询与验证响应不变。

已注册的责任主体可使用其现有的直接测试套件，或属于某个上级已注册作用域的测试套件。仓库自身的直接测试套件对所有参与者开放。任何中间目录、同级项、参与者或依赖关系均不会形成共享测试套件。将仓库显式指定为责任主体，并不使其成为任意文件的后备责任主体。符合条件的测试套件既非被选中的测试，亦非通过结果。

## ENG-006

调用已验证视图的一方必须能够双向导航[作用域树](../../../../../repo/docs/02-architecture/zh-Hans/engineering-scopes.md#common-operations)，且不得从物理路径推断成员关系、项目归属或承诺。系统中仅有一个仓库根目录，其余每个已验证作用域均拥有一个直接上级作用域。组件可拥有不同的[直接组件组](../../../../../repo/docs/03-requirements/zh-Hans/groups.md#group-001)。参与者引用绝不会引入上级作用域或成员。

列出每个已注册的项目一次，包含其作用域、本地项目路径及主要角色；保留每个组件的 [声明用途及适用对象](../../../../../repo/docs/03-requirements/zh-Hans/groups.md#support-commitments)，包括未声明的情况；一个作用域不得从子项目或参与者处获取上述任何信息；保持 [ENG-005](#eng-005) 中的发布与失败边界；此为针对单个稳定检出目录的导航契约，而非关于更改其布局的决策。
