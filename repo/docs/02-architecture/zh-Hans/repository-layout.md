# 仓库布局

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../repository-layout.md) · [术语表](../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

<a name="physical-layout"></a>

## 物理布局

[ADR-0015](adr/0015-use-recursive-scope-slots.md) 规定在检出目录的根位置选择两个槽位。仓库本身代表逻辑上的根作用域 `.`，其自身的资源存储在 `repo/` 目录下；而它的子作用域则位于 `scopes/` 目录中，而非 `repo/` 下。对于任何非根作用域而言，应使用该作用域对应的目录来存放资源，其直接下属子作用域同样应存储在 `scopes/` 目录中。未使用的槽位应被忽略。

```text
./
  AGENTS.md, README.md, native tool and host entry points
  repo/
    repoCatalog.pkl
    docs/  specs/  verification/  tests/  scripts/
  scopes/
    eng/
    Checkout/
      docs/  tests/  shared/
      scopes/
        Orders/
          src/  tests/
          scopes/
            Rules/
    Settlement/
```

在此情况下，Checkout 可以是一个 group，Orders 和 Rules 是其两个 direct member，而 Settlement 是一个 joint contract。为每个 child 使用一个目录段，且与 owner 的类型无关。不允许存在未注册的中间层、位于 asset 目录内部的 owner 或位于 child slot 本身的文件。不区分大小写地保留 slot 名称并拼写为 `scopes`。native project declaration 不是新的 scope。不得将 child 添加到 joint contract。现有的 project 和 test placement rules 仍然适用。不得使用目录来表示 delivery kind 或 audience。

将与发现机制相关的文件保存在其原生位置。[CLI 契约](../../../../scopes/eng/docs/04-contracts/zh-Hans/layout.md) 明确了根目录项及相关的两项检查。若需调整文件存放位置，请执行 `eng verify layout` 命令及 [移动检查](../../06-acceptance/zh-Hans/layout.md#layout-001)。仅依靠模式检查或项目总表检查，无法判断文件放置位置是否合法。

<a name="component-paths"></a>

## 组件路径

首先从[承担该承诺的作用域](engineering-scopes.md)入手。应为每个组件、组件组或联合契约创建一个独立的目录。确保同一组件组的成员文件被存放在同一个目录中；而联合契约本身并不包含任何成员文件。[repoCatalog.pkl](../../../repoCatalog.pkl)文件用于记录各文件之间的归属关系。目录名称用于定位具体的文件位置，而主项目会负责为每个组件分配[组件 ID](../../01-governance/zh-Hans/component-classification.md#component-identity)。

在 `repo/` 目录下，[tests/](../../06-acceptance/zh-Hans/tests/README.md)文件夹存放着仓库测试套件、相应的测试夹具以及通用的 pytest 插件。而[验证所需的数据文件](../../06-acceptance/zh-Hans/verification/README.md)则被保存在每个资产根目录下的 `verification/` 文件夹中，与 `specs/` 文件夹相邻。

[技能交付包](apm-packages.md#source-and-consumer)与 `review-adr` 测试模块拥有相同的责任主体。其中仅有技能交付包会被提供给消费者使用。而[工程 CLI](../../../../scopes/eng/docs/01-governance/zh-Hans/README.md)注册了两个项目：其主项目为组件分配了 ID`eng`，另一个测试项目也由同一责任主体负责维护。

<a name="registration"></a>

## 注册

在添加项目时，需在[项目总表](../../../repoCatalog.pkl)中为每个项目进行一次注册。这包括内部辅助工具项目、私有组件项目以及测试项目。当文件的存放位置发生变化或责任主体发生变更时，需及时更新相应的注册信息。

1. 在仓库相对路径下，将独立的组件置于 `components` 目录，将组件组置于 `groups` 目录。组件组的键为其组路径。在组件组的 `components` 映射中，至少列出其直接成员，键为相对于该组的目录路径，并包含所有子槽位。使用 `jointContracts` 管理 [仅限联合的作用域](../../03-requirements/zh-Hans/joint-contracts.md#joint-001)，键为仓库相对路径。其 `participants` 引用两个或更多不同的、规范的组件 ID，而非路径或项目。除责任主体外，其他任何所有者均不得在联合契约内部启动。
2. 将每个组件的 `primaryProject` 设置为为其提供唯一标识的声明值，其余项目则记录在 `additionalProjects` 中。组件组与联合契约没有主项目，因此其 `projects` 列表仅用于记录其 `tests/` 目录下的验证项目。所有项目路径都是相对于其责任主体的根目录而言的；空列表应被忽略。
3. 在适用的情况下，将[支持承诺](../../01-governance/zh-Hans/component-classification.md#delivery-contract)记录在 `contracts` 中对应的组件条目下。当某个辅助组件独立成体系时，应在同一版本更新中将其声明从 `additionalProjects` 移至新组件的 `primaryProject` 中。
4. 当 `docs/`、`specs/`、`verification/` 和 `tests/` 目录中包含内容时，需要分别创建这些目录。请遵循[文档编写指南](documentation-layout.md)，并检查[原生构建与测试要求](#native-build-and-test-inputs)。

在 [工作目录清单](../../../verification/catalog/example.pkl) 中，`Orders` 选取 `src/Orders.csproj` 作为其主项目，并将规则库、所有测试项目及其共享工具一并列出；`Checkout` 直接注册端到端项目；`OrderAudit` 引用了 `eng` 和 `Orders`，但仅拥有其自身的验证项目。请将主项目保留在 `tests/` 目录之外，并将 [测试套件](../../01-governance/zh-Hans/component-classification.md#tests) 置于责任主体的 `tests/` 目录内。

像 `scopes/review-adr/tests/test_install.py` 这样的测试文件本身不包含项目声明。它属于本地测试套件，无需单独注册。[发现规则](../../03-requirements/zh-Hans/groups.md#discovery) 也将项目与配置文件及测试夹具区分开来。对于示例声明文件，请在测试套件中保留一个 [模板](../../../tests/fixtures/Project.csproj.in)，并将其以原生文件名保存在临时目录中。[发现检查](../../../../scopes/eng/docs/03-requirements/zh-Hans/first-version.md#copies-and-fixtures) 会检查位于 `tests/fixtures/` 目录下的原生文件名。

<a name="native-build-and-test-inputs"></a>

## 原生构建与测试输入参数

从责任主体的 `tests/` 目录开始，该目录与源代码树并列。嵌套组件也可采用相同的布局结构。在 [嵌套场景](../../06-acceptance/zh-Hans/groups.md#group-004) 中，`Rules` 拥有自己的契约。为其分配 `Orders/scopes/Rules/` 路径，并配置独立的 `src/` 和 `tests/` 目录，使其与 `Orders/src/` 和 `Orders/tests/` 分离。

| 生态系统 | 起点 | 如何让父级元素保持独立性 |
| --- | --- | --- |
| [C#](../../06-acceptance/zh-Hans/verification/component-layout.md#c-compile-inputs) | 将主项目文件置于 `src/` 中。为每个测试项目及辅助工具分配各自的目录。 | 在需要时，从 `repo/build/` 导入共享的构建和包默认配置。仅针对库作用域的覆盖应应用于该库项目或其 `src/` 子树。请检查 [这两条导入链](#msbuild-imports)。 |
| [Python](../../06-acceptance/zh-Hans/verification/component-layout.md#python) | 对于单个项目，使用组件级别的 `pyproject.toml` 和 `src/`。对于工作区库及其依赖示例，请将 [项目并排布置](../../06-acceptance/zh-Hans/verification/component-layout.md#workspace-dependencies)。 | 通过路径选择测试套件，同时检查轮包和源代码发行版。 |
| [TypeScript 与 JavaScript](../../06-acceptance/zh-Hans/verification/component-layout.md#typescript-and-javascript) | 将 `package.json` 保留在组件根目录。实现代码使用 `src/`，编译后的包使用单独的输出目录。 | 明确选择本地测试用例。需检查测试类型及源代码类型。确保包的内容仅包含用于交付的输入数据。 |
| [Ruby](../../06-acceptance/zh-Hans/tests/README.md#ruby-gems) | 在组件根目录下保留一个 gemspec 文件、一个 Gemfile 文件以及一个锁定文件。使用 `lib/` 和 `tests/` 目录。 | 应分别限制 Gem 的交付包大小及 RSpec 的选择范围。每个 Gem 都应使用独立的原生交付包。 |
| [APM](apm-packages.md#source-and-consumer) | 将一个技能交付包放入 `src/<skill-name>/` 目录中。 | 应将责任主体的测试以及子组件放置在消费者锁定的目录之外。 |

在添加测试套件时，需将其在 CI 中的选择与其注册状态分开检查。请参阅 [添加 pytest 测试套件](../../06-acceptance/zh-Hans/tests/README.md#adding-a-pytest-suite)，以及原生 [.NET](../../06-acceptance/zh-Hans/tests/README.md#native-net-suites) 和 [Node.js](../../06-acceptance/zh-Hans/tests/README.md#nodejs-workspaces) 的检查流程。

如果 Python 测试项目的解释器或依赖需求不兼容，它可以 [使用自己的锁定文件和 pytest 选择](../../06-acceptance/zh-Hans/tests/README.md#isolated-python-projects)，从而确保应用程序构建与共享脚本环境与其保持独立。

对于单个测试套件，需在其测试项目或目录下运行原生测试命令。组件组测试可引用多个成员，同时将其自身的输入保留在组件组的 `tests/` 目录中。如果责任主体没有测试套件，则保持该选择为空。递归搜索可拾取子组件的测试。

<a name="msbuild-imports"></a>

### MSBuild 会导入这些内容

在添加或移动 C# 项目时，切勿通过选择组件的位置来获取构建配置。这些例外规则仅适用于需要应用它们的原生项目。`Directory.Build.props` 与 `Directory.Packages.props` 属于独立的配置链；在扩展任一配置链时，应用本地覆盖之前，必须显式 `Import` 其包含文件。对于继承版本的情况，请使用 `PackageVersion Update`。

对比受影响的项目、测试、辅助工具及嵌套组件的已评估性质、包版本和编译项。[六项目测试夹具](../../06-acceptance/zh-Hans/verification/component-layout.md#shared-properties-and-package-versions) 展示了正确的范围界定与泄漏问题。请对实际项目和目标框架重复此检查；仅通过夹具测试并不能验证其导入配置的有效性。

## 嵌套组件

单一的依赖关系并不会产生归属关系或组件组成员资格。如果某个组件包含一个独立管理的子组件，应将其单独注册到相同的直接组件组中（如果存在这样的组的话）。例如，应将 `scopes/Orders` 以及 `scopes/Orders/scopes/Rules` 注册到同一个组中的 `components` 映射中；而如果将 `scopes/Checkout/scopes/Orders/scopes/Rules` 单独注册，它就会失去这种成员资格。

为责任主体保留 [整个本地测试树](../../03-requirements/zh-Hans/groups.md#group-004)。将独立子项置于 `Orders/scopes/` 中，而非 `Orders/tests/`。将其放置于该目录内可能导致 [pytest 同时收集两个测试套件](../../06-acceptance/zh-Hans/verification/component-layout.md#python)，即使显式选择了父测试目录。使用 [注册](#registration) 功能将该套件的负责人与辅助工具及测试项目关联起来。项目总表支持一级组件组。

嵌套组件会[继承外部组件的规则](../../01-governance/zh-Hans/document-governance.md#scope-and-inheritance)。若子组件注册无效，其归属关系将未决；切勿将其测试分配给父组件。

<a name="developing-a-component"></a>

## 开发一个组件

新功能、维护、迁移、替换或检查规则本身的变更，均适用同一工作流。评审的基本单位是保证，而非文件或测试数量。

1. 基于 [工程上下文](../../../../scopes/eng/docs/01-governance/zh-Hans/README.md) 和项目总表，明确责任主体、继承的指引及受影响的消费者。在可信检出目录中，利用 [工程追溯](../../../../scopes/eng/docs/04-contracts/zh-Hans/trace.md) 定位关联决策与义务。对照基准进行 [影响分析与规划](../../../../scopes/eng/docs/04-contracts/zh-Hans/planning.md)，二者均不得限制评审。需明确需求、可观测的成功标准及必须可区分的失败情形。针对现有行为，锁定先前修订版并对比其*检查*与代码；若存在缺陷，在该版本中复现并纳入产品追溯。针对新行为，依据既定验收用例验证。
2. 实施前，[对行为进行建模与细化](../../01-governance/zh-Hans/traceability.md#what-is-required)。命名具体步骤及其实现的抽象保证。在同一次变更中，同步更新[责任主体的文档](documentation-layout.md#components-and-tests)、注册信息、依赖锁定及测试选择。校验[源自 Git 的元数据](../../06-acceptance/zh-Hans/verification/component-layout.md#git-derived-metadata)是否符合预期历史。辅助工具须与其责任主体保持关联。
3. 针对每一项 [声明的用途](../../01-governance/zh-Hans/component-classification.md#delivery-contract)，在其实际边界内逐一验证。根据需要，运行构建命令、在源代码树外安装分发版、重新生成评审档案或加载冻结的部署版本。同时，测试具有代表性的故障场景。务必将用于区分场景的检查项保留在测试套件中；一次性实验无法提供回归保护。保持生产环境、计费项及人工检查与常规检查分离。
4. 将预期输入与实际选择及结果进行对比，包括目标变体及反例。如果检查未能发现故障，请停止当前操作并进行修复，重新执行故障测试，确认用例是否能够正常运行。对于每一项发生变化的保证内容，需明确之前的检查项目、其替代方案、目前哪些用例会因此出现错误，以及是否存在任何其他问题。对于所有[覆盖率下降的情况](../../01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks)，都应提交给维护者进行评审和决策。工具的变更并不意味着可以放弃原有的保证要求。

<a name="checking-the-catalog"></a>

## 查看项目总表

当前的 [钩子](../../01-governance/zh-Hans/repository-checks.md#before-a-commit) 检查声明的形状。请单独运行 [`eng verify catalog`](../../../../scopes/eng/docs/03-requirements/zh-Hans/first-version.md#eng-002) 以检查声明与检出目录（包括未注册项目）的一致性。在评审期间，当移动或移除组件时，请针对新增或重新利用的 [声明文件](../../03-requirements/zh-Hans/groups.md#discovery) 和 [比较责任主体](../../03-requirements/zh-Hans/groups.md#comparing-revisions) 进行检查。

## 资料来源

- [ADR-0013](adr/0013-separate-joint-contracts-from-groups.md) 将成员资格与联合契约分离。
- [ADR-0005](adr/0005-keep-tests-with-their-owner.md) 将测试置于其作用域所承诺的行为范围内。
- [ADR-0009](adr/0009-distinguish-groups-components-and-projects.md) 定义了成员资格、身份、支持承诺及项目注册。
