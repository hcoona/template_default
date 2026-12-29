# 已通过作用域验收

> [中文目录](../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../scopes.md) · [术语表](../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

## ENG-005

通过 [VerifiedScopes](../../../src/Ownership.cs) 细化 [ENG-005](../../03-requirements/zh-Hans/scopes.md#eng-005)。使用已验证项目枚举列表中的直接目录及注册的祖先链路径，仅添加明确的仓库测试位置。在获得成功的验证判定之前，不得进行任何扩展操作。

TLA+: [ProjectScopes](../../../specs/ScopeView.tla) → [ExactView](../../../verification/ScopeViewOracle.cfg)

[CLI 对比](../../../tests/test_eng_cli.py)测试了所有默认或请求的输出组合、三种验证结果，以及仓库、组件组和测试套件的存在情况。未注册容器中的目录及其同级测试套件必然存在，但两者均不得用于授权验收检查。要求本地查找结果必须与对应的直接测试套件一致。即使项目总表为空且无测试套件，仓库行依然存在。被阻塞的测试套件无法提供看似完整的视图。在竞争相同的根目录 `repo` 或 `Repo` 下，必须注册有效的主项目。仅凭项目总表验证即可拒绝此类冲突，不得重复发布 `repo/tests`。查询结果不得提供有争议的责任主体，需单独检查无关的责任主体。需变更主机的大小写敏感性：已发布的仓库测试套件必须依据实际磁盘拼写解析回相同的责任主体及指引。独立可寻址的同级目录不属于该测试套件。

在 [PublishPartial](../../../verification/PublishPartial.cfg) 中，失败的检查会导致作用域数据泄露。[TrustDirectory](../../../verification/TrustDirectory.cfg) 允许目录代表已注册的责任主体。应要求指定的违规情况，而非通用的模型失败。模型在 [命令完成](../../02-architecture/zh-Hans/command-protocol.md) 后检查静态投影，而非任意的文件系统变更或进程时序。

检查 [已安装的工具](../../../tests/test_eng_delivery.py) 以及直接构建结果。将所有实际的自动化验收路径与视图进行对比，包括共享测试。若用例在被禁止的位置通过，则该用例无法提供有效的绑定依据。

## ENG-006

通过 [VerifiedScopes](../../../src/Ownership.cs) 细化 [ENG-006](../../03-requirements/zh-Hans/scopes.md#eng-006)。项目封装、组件组成员身份、引用、直接注册及交付声明必须均源自同一次成功的检查。切勿从其他关系重构出任何一种关联。

TLA+: [ScopeTree](../../../specs/ScopeView.tla) → [ExactRelations](../../../verification/ScopeTreeOracle.cfg)

调整 Orders 和 Rules 是否分组、Rules 是否嵌套、Rules 是否包含额外辅助器、其库受众以及哪个组件与 Peer 协同。将全部 32 种输入组合与 [真实 CLI](../../../tests/test_scope_tree.py) 进行对比。特别是：

- 将 Rules 移至 Orders 之下会改变其包围作用域，而非其直接组件组。包含指令的容器或测试套件均不是父级。
- 每个主程序、测试及辅助程序仅出现在其责任主体上。需将责任主体相对路径与角色匹配至直接项目查找结果。两个责任主体可拥有相同的相对辅助程序路径。根目录不包含任何原生主张。
- 第二种交付类型独立于第一种。缺失受众并不等同于私有。参与者变更不影响其他行。
- 若验证失败或不完整，则暂停整个视图。通过 [已安装的工具](../../../tests/test_eng_delivery.py) 重复执行正向与负向检查。

参见 [阴性对照](verification/README.md#scope-tree) 与 [作用域设计](../../05-design/zh-Hans/scopes.md#navigation)。成功的观测结果不能确立发布、测试执行或影响。
