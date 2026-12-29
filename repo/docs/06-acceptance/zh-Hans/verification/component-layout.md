# 组件布局探测工具

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../../../verification/component-layout.md) · [术语表](../../../01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

检查 [GROUP-004](../groups.md#group-004) 是否遵循了 [建议的初始布局方案](../../../02-architecture/zh-Hans/repository-layout.md#native-build-and-test-inputs)。请使用一个临时的 `Checkout/` 组件组，其中包含位于 `Orders/` 的组件、位于 `Orders/Rules/` 的子组件，以及在三个作用域中分别设置的 `tests/` 目录。同时，需检查进入产品的文件以及每次测试运行所选用的用例。

在完成[设置](../../../01-governance/zh-Hans/overview.md#local-checks)后，从仓库根目录运行[SDK、归档文件及集合检查](../../../../tests/test_component_layout.py)以及[APM 安装测试](../../../../../scopes/review-adr/tests/test_install.py)。

```sh
mise exec -- uv run --locked pytest repo/tests/test_component_layout.py scopes/review-adr/tests/test_install.py
```

以下命令描述了在一次性工作区中进行的额外实验。请使用 [生态系统工具](../../../02-architecture/zh-Hans/adr/0006-select-the-initial-ecosystem-toolchains.md#decision) 对选定的示例执行操作。

<a name="c-compile-inputs"></a>

## C# 编译输入文件

请使用 [仓库 SDK](../../../../../global.json) 及针对 `net11.0` 平台的普通 `Microsoft.NET.Sdk` 项目。为每个项目提供一个 C# 源文件。在 `Orders/` 下，将单元测试项目置于 `tests/`，将子库置于 `Rules/src/`，并将其测试置于该子库的 `tests/` 中；此外，在 `Orders/` 之外添加一个组件组测试。使用 `dotnet msbuild <project> -getItem:Compile` 查询应用程序。

| 应用程序项目及其源代码 | 应用程序编译输入文件 |
| --- | --- |
| `Orders/` | `Orders.cs`, `Unit.cs`, `Rules.cs`, `RulesTest.cs` |
| `Orders/src/` | `Orders.cs` |

预期在两种用例中，该组件组测试均不存在。[SDK 包含模式](https://learn.microsoft.com/en-us/dotnet/core/project-sdk/overview#default-includes-and-excludes) 说明了哪些文件会进入编译列表。

<a name="shared-properties-and-package-versions"></a>

### 共享性质与包版本

[MSBuild 测试](../../../../tests/test_component_layout.py)会将[一个模板](../../../../tests/fixtures/Project.csproj.in)复制到临时目录中六个 `.csproj` 文件路径中。该测试会在不重新加载包的情况下评估每个项目，所有项目均继承了可空性检查功能以及集中式的包管理机制。此过程会更新其中一个包的版本，并启用 XML 文档生成功能。将这两项修改合并后，再观察测试结果即可。

| 覆盖位置 | 同时应用了这两种库设置的项目 |
| --- | --- |
| `Orders/src/` | 仅 `Orders.csproj` |
| `Orders/` | 这个库、它的测试程序以及这些测试程序所使用的辅助工具、还有那个“孩子”以及与这个“孩子”相关的测试程序。 |

[构建性质](https://learn.microsoft.com/en-us/visualstudio/msbuild/customize-by-directory)与[核心包版本](https://learn.microsoft.com/en-us/nuget/consume-packages/central-package-management)具有不同的[导入路径链](../../../02-architecture/zh-Hans/repository-layout.md#msbuild-imports)。该测试夹具会对每个外层文件使用 `GetPathOfFileAbove` 作为导入路径，而对于继承自这些外层文件的包，则会使用 `Update`；若需查看实际的导入路径作用域，可使用 `dotnet msbuild <project> -getProperty:GenerateDocumentationFile,ManagePackageVersionsCentrally -getItem:PackageVersion,Compile`。对于多目标项目，则需要为每个目标分别使用 `-p:TargetFramework=<framework>` 来指定相应的导入路径链。

执行检查时，针对三个测试套件使用 MSTest 项目。让父测试同时引用 `Orders/tests/Helper/` 下的父库和辅助库，让组件组测试同时引用这两个产品。在示例的 `global.json` 中选定 SDK 11.0.101、MSTest.Sdk 4.5.3 以及 Microsoft.Testing.Platform 运行器后，每个 `dotnet test --project <suite.csproj>` 仅运行其对应的用例，辅助库作为依赖项进行编译。

## Python

使用包含成员 `Orders` 和 `Orders/Rules` 的 [uv 工作区](https://docs.astral.sh/uv/concepts/projects/workspaces/)。为每个成员创建 `pyproject.toml` 文件，并在 `src/` 下设置模块。[归档测试](../../../../tests/test_component_layout.py) 使用与锁定后的 CLI 捆绑的 [uv 构建后端](https://docs.astral.sh/uv/concepts/build-backend/)。仅在这些临时声明文件中，需从 [mise.lock](../../../../../mise.lock) 获取精确的 `uv_build` 版本。不兼容的需求会导致独立解析，且必须通过 `--offline --no-cache` 失败。

为父模块和子模块提供不同的模块内容。检查轮子和源分发包是否包含父模块在预期路径上的字节数据，并排除测试、私有笔记和子模块。以正确名称替换子模块的字节数据必须失败。使用不同后端时，重复执行归档检查。

对于测试套件实验，请将 pytest 9 放入工作区的开发组件组。使用 [importlib 模式](https://docs.pytest.org/en/stable/explanation/goodpractices.html)，为每个测试根目录提供一个包含独立用例的 `test_local.py`。从锁定的工作区根目录分别运行每个命令。

```sh
uv run --locked --all-packages python -m pytest Orders/tests
uv run --locked --all-packages python -m pytest Orders/Rules/tests
uv run --locked --all-packages python -m pytest tests
```

在 uv 0.13.15 和 pytest 9.2.0 中，每个命令运行一个用例。在干净环境中，仅选择 `--package orders` 会省略工作区的 pytest 依赖。传递 `Orders` 给 pytest 会收集父级和子级的用例。

[嵌套套件检查](../../../../tests/test_component_layout.py) 将独立的 `Rules` 组件从 `Orders/Rules/` 移至 `Orders/tests/Rules/`；现在对 `Orders/tests/` 的显式选择会收集两个用例，即使包声明文件不同；保持独立组件位于 [责任主体的本地测试树之外](../../../03-requirements/zh-Hans/groups.md#group-004)。

[集合测试](../../../../tests/test_component_layout.py)会删除父目录下的 `tests/` 文件夹。当仅配置了 `testpaths` 时，pytest 会发出警告并进行递归搜索，从而收集子目录中的用例；但如果某个路径明确缺失，pytest 将无法收集该用例并直接跳过对该路径的测试。当某个目录中没有测试套件时，pytest 会报告这一情况并忽略对该目录的测试调用。

<a name="workspace-dependencies"></a>

### 工作区的依赖关系

两个项目可以共享同一个责任主体，而无需嵌套其 Python 声明文件。例如，将 `Parser/library/pyproject.toml` 注册为主项目，将 `Parser/demo/pyproject.toml` 注册为附加项目。将两者均设为根 uv 工作区的成员。将测试保留在 `Parser/tests/` 中。从仓库根目录**以及**消费者处检查锁定文件，并检查库归档中的示例文件。

在[离线检查](../../../../tests/test_component_layout.py)中，演示项目通过 `workspace = true` 依赖该库。使用 uv 0.13.15 时，将库的声明文件移至 `Parser/` 并调整工作区成员关系，会使演示项目无法感知外部工作区的存在。尽管两条路径均已注册，锁定操作仍会失败。仅靠[归档检查](#python)无法发现此问题，因为这两个项目彼此之间不存在依赖关系。

<a name="git-derived-metadata"></a>

### 源自 Git 的元数据

工作区锁定检查可在不触发构建后端的情况下复用元数据。对于源自 Git 的版本，需从包目录运行实际的版本命令，并检查生成的 wheel 文件是否与已知提交一致。新的仓库测试夹具可用于验证配方，但无法验证调用方的检出目录或发布历史。

某些工具使用内嵌的 Git 读取器。例如，[NBGV 3.11.202-beta 在处理相对工作树时失败](https://github.com/hcoona/three/issues/2548)，尽管 Git 本身能读取相同的提交。若发生此情况，请保持共享仓库配置不变。在包含预期历史和已提交版本输入的独立克隆中重试。使用原始工作区的锁定命令检查生成的任何 lockfile。报告每个观测结果所覆盖的检出目录。

<a name="typescript-and-javascript"></a>

## TypeScript 与 JavaScript

在包含两个成员的 pnpm 工作区中，为每个包创建 `src/index.ts`，为每个作用域创建 `tests/local.test.ts`。添加 `Orders/docs/note.md`。使用 TypeScript 的 `NodeNext` 模块设置配置 ESM 包。将 TypeScript、Node 类型和 Vitest 安装为工作区开发依赖。从 `Orders/` 运行以下命令。

```sh
pnpm exec vitest run --dir tests
pnpm exec tsc -p tsconfig.json
pnpm exec tsc -p tsconfig.build.json
pnpm pack --pack-destination ../archives
```

在 Node 26.15.0、pnpm 12.29.0、Vitest 5.1.2 和 TypeScript 7.0.2 环境下，以下组合可区分作用域检查与误导性结果。

| 检查 | 配置方式与预期结果 | 控制 |
| --- | --- | --- |
| 测试套件 | [`--dir tests`](https://vitest.dev/config/dir) 在此处运行时，会从每个作用域选取一个用例。 | 在 `Orders/` 中省略该选项，子用例也会运行。 |
| 类型检查 | 将 `noEmit` 和 [include](https://www.typescriptlang.org/tsconfig/include.html) 均设置为 `src` 与 `tests`。在测试中将字符串赋值给数字，预期出现 TS2322 错误。 | 即使存在上述错误，下面的生产构建版本依然能够正常运行。 |
| 构建 | 扩展检查配置，仅包含 `src`，将 `noEmit` 设置为 false，将 `rootDir` 设置为 `src` 并将 `outDir` 设置为 `dist`。从干净的输出目录开始。 | 检查输出结果。应仅出现 `dist/index.js` 文件。 |
| 包 | 导出 `./dist/index.js` 并设置 `"files": ["dist"]`。该 [tarball](https://pnpm.io/cli/pack) 包含声明文件和构建后的模块。 | 移除 `files` 且无任何忽略规则。测试代码、文档及嵌套的包均会被归档。 |

对于以 JavaScript 包形式发布的源代码，应对 `.js` 文件执行相同操作，将 `./src/index.js` 设为导出文件，并将 `"files": ["src"]` 作为配置项。此时无需执行构建操作，生成的 tarball 文件中仅包含声明文件和源代码模块。当使用 `allowJs` 和 `checkJs` 配置选项时，如果 JSDoc 中的 `number` 类型字段被赋予字符串值，编译过程中将会产生 TS2322 错误。

<a name="apm-local-dependency"></a>

## APM 本地依赖项

使用 [包](../../../../../scopes/review-adr/src/review-adr/) 和 [测试](../../../../../scopes/review-adr/tests/) 的临时副本。在一个副本中保持当前的布局；在另一个副本中，将包的 `apm.yml` 和 `SKILL.md` 移至组件根目录。为每个副本创建一个新的 [本地消费者](../../../02-architecture/zh-Hans/apm-packages.md#second-workspace)，使其指向该包目录。

运行 `apm install --no-frozen`，然后运行 `apm install --frozen`。两者均应通过。向其中一个文件追加注释并重新尝试冻结安装。在下一次用例执行前恢复该文件。锁定状态应保持不变。

| 包目录 | 消费者接收到 `tests/test_install.py` 文件 | 编辑测试用例 | 编辑已创建的 `SKILL.md` 文件。 |
| --- | --- | --- | --- |
| 组件根目录 | 是的 | 快照不匹配 | 快照不匹配 |
| `src/review-adr/` | 否 | 通过 | 快照不匹配 |

[消费者测试](../../../../../scopes/review-adr/tests/test_install.py) 涵盖 `src/review-adr/` 用例。
