# 组件布局探测工具

> [中文目录](../../../01-governance/zh-Hans/index.md) · [原文](../../../../verification/component-layout.md) · 简体中文机器译本，请以原文为准。

请根据[建议的初始布局](../../../02-architecture/zh-Hans/repository-layout.md#native-build-and-test-inputs)检查[GROUP-004](../groups.md#group-004)文档。创建一个临时的 `Checkout/` 组件组，在 `Orders/` 作用域下放置一个组件，在 `Orders/Rules/` 作用域下放置一个子组件，同时在三个作用域下都创建一个 `tests/` 目录。需要检查所有被纳入产品的文件，以及每次测试运行所选用的测试用例。

在完成[设置](../../../01-governance/zh-Hans/overview.md#local-checks)后，从仓库根目录运行[SDK、归档文件及集合文件的检查](../../../../tests/test_component_layout.py)以及[APM 安装测试](../../../../../scopes/review-adr/tests/test_install.py)。

```sh
mise exec -- uv run --locked pytest repo/tests/test_component_layout.py scopes/review-adr/tests/test_install.py
```

以下命令描述了在一次性工作区中进行的额外实验。对于所选的示例，请使用[生态系统工具](../../../02-architecture/zh-Hans/adr/0006-select-the-initial-ecosystem-toolchains.md#decision)来执行相应操作。

<a name="c-compile-inputs"></a>

## C# 编译输入文件

使用[仓库 SDK](../../../../../global.json)以及针对 `net11.0` 平台的普通 `Microsoft.NET.Sdk` 项目。为每个项目创建一个 C# 源文件。在 `Orders/` 目录下，将单元测试项目放在 `tests/` 目录中，将子库放在 `Rules/src/` 目录下，其对应的测试代码则放在该子库的 `tests/` 目录中。此外，还需在 `Orders/` 目录之外添加一个组件组测试。可以使用 `dotnet msbuild <project> -getItem:Compile` 命令来编译整个应用程序。

| 应用程序项目及其源代码 | 应用程序编译输入文件 |
| --- | --- |
| `Orders/` | `Orders.cs`, `Unit.cs`, `Rules.cs`, `RulesTest.cs` |
| `Orders/src/` | `Orders.cs` |

可以预期，在这两种情况下都不会进行组件组测试。[SDK 包含的规则文件](https://learn.microsoft.com/en-us/dotnet/core/project-sdk/overview#default-includes-and-excludes)中明确说明了哪些文件会被纳入编译列表。

<a name="shared-properties-and-package-versions"></a>

### 共享属性与包版本

[MSBuild 测试](../../../../tests/test_component_layout.py)会将[一个模板](../../../../tests/fixtures/Project.csproj.in)复制到临时目录中六个 `.csproj` 文件所在的路径中。该测试会直接评估这些项目，而不会重新安装任何包。所有项目都继承了可空性检查功能以及集中式的包管理机制。此测试还会更新其中一个包的版本，并启用 XML 文档生成功能。请将这两项修改合并在一起，然后观察测试结果。

| 覆盖位置 | 同时具备这两种库设置的项目 |
| --- | --- |
| `Orders/src/` | 仅 `Orders.csproj` |
| `Orders/` | 该库及其测试用例，还有这些测试用例所依赖的辅助工具、子模块以及针对这些子模块编写的测试用例 |

[构建属性](https://learn.microsoft.com/en-us/visualstudio/msbuild/customize-by-directory)与[中心包版本](https://learn.microsoft.com/en-us/nuget/consume-packages/central-package-management)拥有不同的[导入路径链](../../../02-architecture/zh-Hans/repository-layout.md#msbuild-imports)。该测试夹具会对每个外层文件使用 `GetPathOfFileAbove` 函数来获取导入路径，而对于继承自这些外层文件的包，则会使用 `Update` 函数来处理导入路径。可以使用 `dotnet msbuild <project> -getProperty:GenerateDocumentationFile,ManagePackageVersionsCentrally -getItem:PackageVersion,Compile` 命令来检查实际的作用域。对于多目标项目，需要为每个目标分别执行该命令，并在命令中添加 `-p:TargetFramework=<framework>` 参数。

对于执行检查，可以使用 MSTest 为这三个测试套件编写测试用例。让父级测试同时引用 `Orders/tests/Helper/` 目录下的父库和辅助库；而组件组测试则应引用这两个产品相关的代码。在示例的 `global.json` 文件中选择了 SDK 11.0.101、MSTest.Sdk 4.5.3 以及 Microsoft.Testing.Platform 运行器后，每次执行 `dotnet test --project <suite.csproj>` 命令时，都会仅运行此测试套件中的测试用例。这些辅助工具会作为依赖项被编译进来。

## Python

请使用一个包含 `Orders` 模块以及 `Orders/Rules` 模块的 [uv workspace](https://docs.astral.sh/uv/concepts/projects/workspaces/)。为这两个模块分别创建一个 `pyproject.toml` 文件，并将它们放在 `src/` 目录下。[archive test](../../../../tests/test_component_layout.py) 使用与锁定版的 CLI 一同提供的 [uv build backend](https://docs.astral.sh/uv/concepts/build-backend/) 进行测试。仅在这些临时清单中，才需要从 [mise.lock](../../../../../mise.lock) 文件中获取确切的 `uv_build` 版本。如果存在不兼容的需求，就必须分别进行处理，且测试过程必须使用 `--offline --no-cache` 参数来确保失败。

为父模块和子模块设置不同的内容。确认轮子文件及源代码分发包中，父模块的数据确实存储在预定的路径下；同时，应删除测试用例、私有笔记以及子模块的相关内容。如果将子模块的数据以错误的名称替换到父模块中，系统应该会报错。在使用不同的后端服务时，也需要重复进行上述检查。

在本次测试套件实验中，需将 pytest 9 放入工作区的开发组件组中。使用[importlib 模式](https://docs.pytest.org/en/stable/explanation/goodpractices.html)，为每个测试根目录创建一个包含特定测试用例的 `test_local.py` 文件。然后从被锁定的工作区根目录分别执行这些命令。

```sh
uv run --locked --all-packages python -m pytest Orders/tests
uv run --locked --all-packages python -m pytest Orders/Rules/tests
uv run --locked --all-packages python -m pytest tests
```

在 uv 0.13.15 和 pytest 9.2.0 版本中，每个命令都会执行一个测试用例。在干净的环境中，仅使用 `--package orders` 选项时，pytest 会忽略工作区中相关的依赖关系；而当传递 `Orders` 参数给 pytest 时，它会同时收集父级和子级的测试用例结果。

[嵌套测试套件检查](../../../../tests/test_component_layout.py)将独立的 `Rules` 组件从 `Orders/Rules/` 目录移至 `Orders/tests/Rules/` 目录。如今，对 `Orders/tests/` 的明确选择能够涵盖这两种情况，即使这些组件的包清单不同也是如此。应将独立的组件放置在[责任主体的本地测试目录之外](../../../03-requirements/zh-Hans/groups.md#group-004)。

[集合测试](../../../../tests/test_component_layout.py)会删除父目录下的 `tests/` 文件夹。当仅配置了 `testpaths` 时，pytest 会发出警告并进行递归搜索，从而收集子目录中的测试用例；但如果某个路径明确被遗漏，pytest 将无法收集该路径下的测试用例。当不存在本地测试套件时，应报告这一情况并跳过相应的测试调用。

<a name="workspace-dependencies"></a>

### 工作区依赖关系

两个项目可以共享同一责任主体，无需嵌套 Python 清单。例如，将 `Parser/library/pyproject.toml` 注册为主项目，将 `Parser/demo/pyproject.toml` 注册为附加项目。将两者都设为根 uv 工作区的成员，测试保留在 `Parser/tests/` 中。分别从仓库根目录**和**使用方检查锁文件，并检查库归档中是否包含示例文件。

在[离线探针](../../../../tests/test_component_layout.py)中，该演示依赖于包含 `workspace = true` 的库。当使用 uv 0.13.15 版本时，如果将该库的清单位置改为 `Parser/` 并调整工作区的成员关系，那么外部工作区就会在演示中被隐藏起来。尽管这两条路径都已经注册过了，锁定操作仍然会失败。而[归档检查](#python)本身却无法检测到这种问题：它的两个项目之间不存在任何依赖关系。

<a name="git-derived-metadata"></a>

### 由 Git 生成的元数据

工作区锁定检查可以在不使用构建后端的情况下重用元数据。对于基于 Git 实现的版本，可以从包目录中运行相应的命令，并将生成的测试文件与已知的 Git 提交记录进行对比验证。新的测试夹具可以用来测试相关流程，但无法验证调用方的检出目录内容或发布历史记录。

某些工具会使用内嵌的 Git 解析器。例如，[NBGV 3.11.202-beta 在处理相对工作树时出现了问题](https://github.com/hcoona/three/issues/2548)，尽管 Git 本身能够正常读取这些提交记录。如果遇到这种情况，请确保共享仓库的配置保持不变，然后尝试使用包含正确历史记录和提交版本的独立克隆环境进行重新操作。使用原始工作区的命令来检查所有生成的锁文件，确认它们是否与相应的锁文件匹配。同时，需要记录下每个观测结果所对应的检出目录信息。

<a name="typescript-and-javascript"></a>

## TypeScript 与 JavaScript

在一个包含相同两个成员的 pnpm 工作区中，为每个包创建一个 `src/index.ts` 文件，为每个作用域创建一个 `tests/local.test.ts` 文件。同时添加 `Orders/docs/note.md` 文件。使用带有 TypeScript 的 `NodeNext` 模块设置的 ESM 包。将 TypeScript、Node 类型库以及 Vitest 添加为工作区的开发依赖项。然后从 `Orders/` 目录下运行以下命令。

```sh
pnpm exec vitest run --dir tests
pnpm exec tsc -p tsconfig.json
pnpm exec tsc -p tsconfig.build.json
pnpm pack --pack-destination ../archives
```

在 Node 26.15.0、pnpm 12.29.0、Vitest 5.1.2 和 TypeScript 7.0.2 的环境下，以下对比有助于区分那些属于作用域检查导致的错误结果与那些其实会产生误导性的输出结果。

| 检查 | 配置方式与预期结果 | 控制 |
| --- | --- | --- |
| 测试套件 | [`--dir tests`](https://vitest.dev/config/dir)在运行时会从每个作用域中选取一个用例进行执行。 | 即使省略了 `Orders/` 目录中的相关选项，子案例也会被执行。 |
| 类型检查 | 将 `noEmit` 和 [包含](https://www.typescriptlang.org/tsconfig/include.html) 都设置为 `src` 和 `tests`。在测试中，将一个字符串赋值给一个数字。应符合 TS2322 标准。 | 即使存在上述错误，下面的生产版本构建过程仍然能够顺利完成。 |
| 构建 | 扩展检查配置，只包含 `src`，将 `noEmit` 设为 false，`rootDir` 设为 `src`，`outDir` 设为 `dist`。开始前确保输出目录为空。 | 检查输出结果。应该只有 `dist/index.js` 这一个文件出现。 |
| 软件包 | 导出 `./dist/index.js`，并将 `"files": ["dist"]` 设置为文件列表。该 [tarball](https://pnpm.io/cli/pack) 文件中包含了清单以及编译后的模块文件。 | 删除 `files`，且不应用任何忽略规则。测试代码、文档以及嵌套的包都会被包含在归档文件中。 |

对于以清单格式提供的 JavaScript 包源代码，应对 `.js` 文件执行相同的操作，将 `./src/index.js` 设为导出文件，并将 `"files": ["src"]` 作为配置项。此时无需执行构建操作，因为生成的 tarball 中仅包含清单文件和源代码模块。当使用 `allowJs` 和 `checkJs` 配置选项时，如果 JSDoc 中的 `number` 类型被赋予了字符串值，编译过程中将会出现 TS2322 错误。

<a name="apm-local-dependency"></a>

## APM 本地依赖项

请使用[该包](../../../../../scopes/review-adr/src/review-adr/)及[相关测试文件](../../../../../scopes/review-adr/tests/)的临时副本。其中一个副本应保持原有的文件结构；在另一个副本中，将该包中的 `apm.yml` 文件与 `SKILL.md` 文件移至该组件的根目录下。为每个副本配置一个新的[使用方](../../../02-architecture/zh-Hans/apm-packages.md#second-workspace)，使其能够指向相应的包目录。

先运行 `apm install --no-frozen`，然后再运行 `apm install --frozen`。这两个操作都应该能够成功通过。在其中一个文件中添加一条注释，然后重新尝试执行冻结后的安装流程。在下一次测试之前，请恢复该文件的原始状态。这样，锁定状态应该会保持不变。

| 软件包目录 | 使用方收到了 `tests/test_install.py` 文件。 | 修改测试用例 | 编辑已创建的 `SKILL.md` 文件 |
| --- | --- | --- | --- |
| 组件根目录 | 是的 | 快照不匹配 | 快照不匹配 |
| `src/review-adr/` | 不 | 通过 | 快照不匹配 |

[使用方测试](../../../../../scopes/review-adr/tests/test_install.py)涵盖了 `src/review-adr/` 这个案例。
