# 仓库布局

> [中文目录](../../01-governance/zh-Hans/index.md) · [原文](../repository-layout.md) · 简体中文机器译本，请以原文为准。

<a name="physical-layout"></a>

## 物理布局

[ADR-0015](adr/0015-use-recursive-scope-slots.md)规定在检出目录的根层选择两个位置进行存储。仓库是逻辑上的根目录 `.`，其自身的资源存储在 `repo/` 目录下；而它的子作用域则存储在 `scopes/` 目录中，而非 `repo/` 目录内。对于任何非根作用域而言，应使用该作用域对应的目录来存放资源，其直接下属作用域则仍存储在 `scopes/` 目录中。未使用的位置应被忽略。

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

在这种情况下，检出目录可以作为一个组件组，订单和规则可以作为它的两个直接成员，而结算则构成一个联合契约。对于每个子节点，无论其责任主体类型如何，都应使用单独的目录段进行存储。不允许存在未注册的中间层，也不允许责任主体位于资产目录内部或子节点所在的文件中。作用域名称应不区分大小写，统一命名为 `scopes`。原生项目的声明并不构成新的作用域；切勿在联合契约中添加子项目，现有的项目与测试部署规则依然有效。同时，也不得使用目录来标识交付类型或目标受众。

应将那些对发现过程敏感的文件保存在它们的原生位置。[CLI 契约](../../../../scopes/eng/docs/04-contracts/zh-Hans/layout.md)中明确了相关根目录条目及所需的两项检查步骤。要完成文件放置操作，需运行 `eng verify layout` 命令，并执行[移动检查](../../06-acceptance/zh-Hans/layout.md#layout-001)流程。仅依靠模式检查或目录清单检查是无法确定文件放置是否合法的。

<a name="component-paths"></a>

## 组件路径

首先确定[拥有该承诺的组件的作用域](engineering-scopes.md)。应为每个组件、组件组或联合契约创建一个独立的目录。确保同一组件组的各个文件被保存在同一个目录中；联合契约本身并不包含任何成员文件。[repoCatalog.pkl](../../../repoCatalog.pkl)文件用于记录各文件之间的归属关系，目录名称则用于定位文件的位置。主项目会为每个组件分配唯一的[组件 ID](../../01-governance/zh-Hans/component-classification.md#component-identity)。

在 `repo/` 目录中，[tests/](../../06-acceptance/zh-Hans/tests/README.md)文件夹存放着测试套件、相应的测试夹具以及通用的 pytest 插件。而[验证所需的数据文件](../../06-acceptance/zh-Hans/verification/README.md)则被保存在每个资产根目录下的 `verification/` 文件夹中，与 `specs/` 文件夹位于同一位置。

[技能包](apm-packages.md#source-and-consumer)与 `review-adr` 测试模块拥有相同的责任主体。只有技能包会被提供给使用方，而[工程 CLI](../../../../scopes/eng/docs/01-governance/zh-Hans/README.md)则关联了两个注册项目：其中主项目提供了组件 ID `eng`，而额外的测试项目也与该责任主体相关联。

<a name="registration"></a>

## 注册

在添加项目时，需在[目录清单](../../../repoCatalog.pkl)中为其进行注册。所有内部辅助工具、私有组件项目以及测试项目都应包含在内。当文件的路径发生变更或责任主体发生调整时，应及时更新相应的注册信息。

1. 按仓库相对目录对 `components` 中的关键独立组件以及 `groups` 中的组件组进行分类。每个组件组的标识是其组路径。在该组件组的 `components` 映射中，至少列出一个直接成员组件，这些成员组件的键值对应以相对于该组件组的目录位置为键。请确保包含所有的子组件。对于[仅限联合作用域的情况](../../03-requirements/zh-Hans/joint-contracts.md#joint-001)，请使用 `jointContracts`，这些契约按仓库相对路径进行排序。其中的 `participants` 项会引用两个或更多不同的、规范的组件 ID，而不是路径或项目名称。任何其他责任主体都不得在联合契约中创建新的元素。
2. 将每个组件的 `primaryProject` 设置为用于标识其身份的声明内容，其余部分则填写到 `additionalProjects` 中。组件组与联合契约没有主项目，因此只需将其 `projects` 列表用于验证属于它们自身 `tests/` 下的项目即可。所有项目路径都是相对于其责任主体的根目录而言的；对于空列表，请直接省略。
3. 在适用的情况下，将针对该组件的[支持承诺](../../01-governance/zh-Hans/component-classification.md#delivery-contract)记录在 `contracts` 中相应的契约中。当某个辅助组件变得独立时，应在同一次修改操作中，将其声明从 `additionalProjects` 中移至新组件的 `primaryProject` 中。
4. 当 `docs/`、`specs/`、`verification/` 和 `tests/` 目录中包含内容时，需要分别为它们创建相应的目录。请遵循[文档编写指南](documentation-layout.md)，并参考[原生构建与测试要求](#native-build-and-test-inputs)。

在[已处理的目录清单](../../../verification/catalog/example.pkl)中，`Orders` 将其主要项目设置为 `src/Orders.csproj`。该目录清单同时列出了规则库、所有测试项目及其共享工具。`Checkout` 会直接注册这些端到端的项目。`OrderAudit` 会引用 `eng` 和 `Orders`，但仅负责其中包含的验证项目。请确保将主要项目放在 `tests/` 目录之外，而将[测试套件](../../01-governance/zh-Hans/component-classification.md#tests)放在责任主体的 `tests/` 目录中。

像 `scopes/review-adr/tests/test_install.py` 这样的测试文件本身并不包含任何项目声明。它属于相应的本地测试套件，无需进行单独的注册操作。[发现规则](../../03-requirements/zh-Hans/groups.md#discovery)也将项目与配置文件及测试夹具区分开来。对于示例清单文件，可以在测试套件中保留一个[模板](../../../tests/fixtures/Project.csproj.in)，并将其以原生文件名保存在临时目录中。[发现检查](../../../../scopes/eng/docs/03-requirements/zh-Hans/first-version.md#copies-and-fixtures)会检查 `tests/fixtures/` 目录下的原生文件名。

<a name="native-build-and-test-inputs"></a>

## 原生构建与测试输入参数

从责任主体源代码树旁的 `tests/` 目录开始。嵌套组件也可以采用相同的结构。在[嵌套场景](../../06-acceptance/zh-Hans/groups.md#group-004)中，`Rules` 组件拥有自己的契约文件，因此应将其存储在 `Orders/scopes/Rules/` 目录下，并为其配置独立的 `src/` 和 `tests/` 目录，这些目录应与 `Orders/src/` 和 `Orders/tests/` 分开设置。

| 生态系统 | 起点 | 如何让父类保持独立性 |
| --- | --- | --- |
| [C#](../../06-acceptance/zh-Hans/verification/component-layout.md#c-compile-inputs) | 将主项目文件放在 `src/` 目录中。为每个测试项目及辅助工具分别创建独立的目录。 | 在需要时，可以从 `repo/build/` 导入共享的构建和打包配置。仅对库项目或其 `src/` 子树生效的修改才会影响库本身。请查看[这两种导入机制](#msbuild-imports)。 |
| [Python](../../06-acceptance/zh-Hans/verification/component-layout.md#python) | 对于某个具体项目，可以使用组件级别的 `pyproject.toml` 文件以及 `src/` 目录结构。而对于工作区中的库及其依赖项，可以[将多个项目并排部署](../../06-acceptance/zh-Hans/verification/component-layout.md#workspace-dependencies)来进行管理。 | 通过路径来选择相应的测试套件，然后检查轮子文件以及源代码分布情况。 |
| [TypeScript 与 JavaScript](../../06-acceptance/zh-Hans/verification/component-layout.md#typescript-and-javascript) | 请将 `package.json` 文件放在组件的根目录中。实现代码应存储在 `src/` 目录下，而编译后的包则应保存在单独的输出目录中。 | 明确选择需要执行的本地测试。同时检查测试类型以及源代码类型。确保包的内容仅包含用于交付的输入数据。 |
| [Ruby](../../06-acceptance/zh-Hans/tests/README.md#ruby-gems) | 在组件根目录下保留一个 gemspec 文件、一个 Gemfile 文件以及一个 lock 文件。文件目录结构应使用 `lib/` 和 `tests/` 来划分。 | 应分别限制 Gem 包的大小以及 RSpec 版本的选择。对于每个 Gem 包，都应使用全新的原生包版本。 |
| [APM](apm-packages.md#source-and-consumer) | 将相应的技能包放在 `src/<skill-name>/` 目录中。 | 将责任主体对应的测试代码及组件放在使用方所锁定的目录之外。 |

在添加测试套件时，需要分别检查其在 CI 中的配置情况以及注册状态。详情请参阅[如何添加 pytest 测试套件](../../06-acceptance/zh-Hans/tests/README.md#adding-a-pytest-suite)，以及针对原生 [.NET](../../06-acceptance/zh-Hans/tests/README.md#native-net-suites)和[Node.js](../../06-acceptance/zh-Hans/tests/README.md#nodejs-workspaces)平台的检测流程。

如果一个 Python 测试项目的解释器或依赖需求与其他项目不兼容，那么它可以使用[自己的锁机制以及 pytest 的选择机制](../../06-acceptance/zh-Hans/tests/README.md#isolated-python-projects)来确保独立性。这样，应用程序的构建过程以及共享的脚本环境就可以与这个测试项目保持独立状态。

对于单个测试套件，可以直接在其对应的测试项目或目录中运行原生命令来进行测试。组件组测试可以引用多个成员，但这些成员的测试输入文件应保存在该组件组的 `tests/` 目录下。如果某个责任主体没有属于自己的测试套件，可以选择不填写该选项。系统会进行递归搜索，从而包含该责任主体下属的所有测试任务。

<a name="msbuild-imports"></a>

### MSBuild 导入

添加或移动 C# 项目时，不要为了获取构建设置而选择组件位置。每项例外只适用于需要它的原生项目。`Directory.Build.props` 和 `Directory.Packages.props` 各有独立的导入链。扩展任意一条链时，先显式 `Import` 上层文件，再应用本地覆盖。要修改继承的版本，请使用 `PackageVersion Update`。

比较受影响的项目、测试用例、辅助工具以及嵌套组件在评估属性、组件版本及编译项方面的差异。[六项目测试夹具](../../06-acceptance/zh-Hans/verification/component-layout.md#shared-properties-and-package-versions)示例展示了正确的作用域界定机制以及潜在的泄漏问题。需要对实际项目和目标框架重复进行此类检查；一个通过测试的测试夹具并不能证明这些项目和框架的导入逻辑是正确的。

## 嵌套组件

单独存在依赖关系并不会产生归属关系或成员资格。如果某个组件包含一个独立管理的子组件，应将其在相同的直接组件组中单独注册。例如，应将 `scopes/Orders` 以及 `scopes/Orders/scopes/Rules` 注册到同一组件组的 `components` 映射中。如果将 `scopes/Checkout/scopes/Orders/scopes/Rules` 单独注册，那么它就会失去这种成员资格。

将[整个本地测试树](../../03-requirements/zh-Hans/groups.md#group-004)保留给其责任主体。应将其放在 `Orders/scopes/` 目录下，而非 `Orders/tests/` 目录中。这样，即使明确指定了父测试目录，pytest 也能[收集这两个测试套件](../../06-acceptance/zh-Hans/verification/component-layout.md#python)。需要为该测试套件的责任主体[注册](#registration)辅助工具和测试项目。目录清单目前仅支持一层组件组结构。

嵌套组件[会继承外部组件的规则](../../01-governance/zh-Hans/document-governance.md#scope-and-inheritance)。如果子组件的注册无效，那么其归属关系将无法确定。因此，切勿将针对该子组件的测试任务分配给其父组件。

<a name="developing-a-component"></a>

## 开发组件

对于新的功能开发、维护工作，以及检查规则的调整或替换，都应采用相同的工作流程。评审的基本单位是保证，而不是文件数量或测试用例的数量。

1. 根据[eng 背景信息](../../../../scopes/eng/docs/01-governance/zh-Hans/README.md)及目录清单，明确责任主体、继承的指导原则以及受影响的使用方。在可信任的检出目录环境中，利用[eng 追踪功能](../../../../scopes/eng/docs/04-contracts/zh-Hans/trace.md)查找相关的决策与义务内容。将[影响分析及应对计划](../../../../scopes/eng/docs/04-contracts/zh-Hans/planning.md)与基准数据进行对比；任何命令均不得限制评审流程的进行。明确各项需求、能够体现行为成功与否的标志，以及必须能够区分的成功与失败标准。对于现有的功能行为，应参考之前的修订版本，对比其检查项及代码内容；如果存在已知缺陷，应在当前环境中重现该缺陷，并将其与产品的缺陷跟踪系统关联起来进行管理。而对于新添加的功能行为，则应依据规定的验收标准来进行测试。
2. 在实施之前，[先对相关行为进行建模并细化设计](../../01-governance/zh-Hans/traceability.md#what-is-required)。为具体的实施步骤以及其所对应的保证内容分别命名。在同一次变更中，更新[责任主体的文档](documentation-layout.md#components-and-tests)、注册信息、依赖关系锁定设置以及测试用例的选择。同时检查[Git 中记录的元数据](../../06-acceptance/zh-Hans/verification/component-layout.md#git-derived-metadata)，确保其内容与预期的开发历史相符。辅助工具应与其对应的责任主体保持关联。
3. 针对每一个[声明的用途](../../01-governance/zh-Hans/component-classification.md#delivery-contract)，都应在其实际应用边界范围内进行测试。根据需要，可以运行相应的命令、在源代码树之外安装软件分发版本、重新构建审查用测试套件，或者加载已冻结的部署环境进行测试。同时，也应当针对可能出现的故障情况编写相应的测试用例。请确保这些用于区分不同测试情况的测试套件被妥善保留；仅进行一次性的实验并不足以起到防止回归错误的作用。此外，应将那些需要实时执行、会产生费用以及需要人工参与的测试与其它测试区分开来进行管理。
4. 将预期的输入与实际的选择结果进行对比，包括目标变体及反例。如果检查未能发现故障，应立即停止并加以修复，然后重新进行测试以确认故障是否已被消除；只有在确认故障确实得到解决后，才能继续验证正常工作情况。对于每一个发生变化的保证条件，都需要明确之前的检查内容、新的替代方案、目前哪些情况会不再符合要求，以及是否存在任何仍未解决的差距。对于任何[覆盖范围减少的情况](../../01-governance/zh-Hans/repository-checks.md#reviewing-changes-to-checks)，都应提交给相关人员进行评审，并由维护者作出最终决定。工具的变更并不意味着可以放弃原有的保证。

<a name="checking-the-catalog"></a>

## 检查目录清单

[当前钩子](../../01-governance/zh-Hans/repository-checks.md#before-a-commit)用于检查声明的格式是否正确。需单独运行[`eng verify catalog`](../../../../scopes/eng/docs/03-requirements/zh-Hans/first-version.md#eng-002)来检测所有声明与检出目录中的内容是否一致，包括那些未注册的项目。在评审过程中，当添加或重新使用某些组件时，应使用[发现规则](../../03-requirements/zh-Hans/groups.md#discovery)和[比较各责任主体之间的差异](../../03-requirements/zh-Hans/groups.md#comparing-revisions)来验证相关清单的内容是否正确。

## 来源

- [ADR-0013](adr/0013-separate-joint-contracts-from-groups.md) 将会员资格与联合契约区分开来。
- [ADR-0005](adr/0005-keep-tests-with-their-owner.md)要求将那些其作用域能够确保预期行为的测试纳入测试范围中。
- [ADR-0009](adr/0009-distinguish-groups-components-and-projects.md) 规定了会员资格、身份认定、支持承诺以及项目注册的相关事宜。
