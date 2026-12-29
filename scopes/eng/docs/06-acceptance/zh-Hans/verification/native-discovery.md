# 项目声明探针

> [中文目录](../../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../../../../verification/native-discovery.md) · 简体中文机器译本，请以原文为准。

这些观测结果为[ENG-002](../../../03-requirements/zh-Hans/first-version.md#project-declarations)提供了参考依据。这些测试使用了原生工具，而非[CLI 验收用例](../first-version.md#candidate-evidence)。请先使用路径中的[仓库工具](../../../../../../repo/docs/01-governance/zh-Hans/overview.md#local-checks)，并在新的临时目录中运行每个测试用例。仅使用下面提供的示例输入数据。需要注意的是，发现功能本身不应影响候选版本的执行状态。

<a name="test-collection"></a>

## 测试用例集

[人工技能检查](../../../../../review-docs/docs/06-acceptance/zh-Hans/tests/README.md)对应的责任主体没有可执行的测试文件。根目录下的[pytest 配置文件](../../../../../../pyproject.toml)也指定在所有组件的 `tests/` 目录之外进行仓库验证。[pytest 搜索路径](https://docs.pytest.org/en/stable/reference/reference.html#confval-testpaths)指明了用于收集测试用例的位置。

在一次性使用的测试结构中，对 `Unowned/tests/test_example.py` 文件进行模块级调用，这样会在该文件旁边生成一个空的标记文件。定义一个测试用例，使其在被执行时会失败。然后将这些测试代码复制到 `Orders/tests/fixtures/tests/test_example.py` 文件中。在 `Orders/tests/` 目录下再创建一个普通的测试用例，并在 `conftest.py` 文件中设置 `collect_ignore = ["fixtures"]`。接下来，分别使用 `pytest --collect-only -q` 命令来运行这些测试用例。

| 论点 | 使用 pytest 9.2.0 进行的观测结果 |
| --- | --- |
| `Orders/tests` | 仅适用于普通情况，不适用于标记用途。 |
| `Unowned/tests` | 有一个案例：在导入该模块时，系统会自动为其生成相应的标记文件。 |
| `Orders/tests/fixtures/tests` | 相同的测试夹具也被收集起来，并被赋予了各自的标识符。 |

没有任何测试用例被执行。仅仅是数据收集这一操作就导致了检出目录的变更。因此，[位置检测](../../../03-requirements/zh-Hans/first-version.md#test-locations)过程使用了静态观测结果来进行判断。

## MSBuild

复制仓库中的[global.json](../../../../../../global.json)文件。在 `Orders/src/Orders.csproj` 中添加一个以 `net11.0` 为目标框架的简单 `Microsoft.NET.Sdk` 项目，并将其原封不动地复制到 `Orders/tests/fixtures/Orders.csproj` 中。在另外两个目录中，也使用相同的文件名创建内容分别为 `<Project />` 和 `<NotAProject/>` 的文件。然后从每个目录中运行以下命令。

```sh
dotnet msbuild Orders.csproj -getProperty:MSBuildProjectName
```

在使用 .NET SDK 11.0.101 时，前三个文件返回了 `Orders` 数据；但最后一个文件在处理过程中出现了 MSB4068 错误。[MSBuild 的根元素](https://learn.microsoft.com/en-us/visualstudio/msbuild/project-element-msbuild)有助于识别这些无效文件，而名称解析过程也无法说明其中某个文件实际上是测试用例输入文件。

对于[只读检查](../../../05-design/zh-Hans/first-version.md#reading-the-checkout)而言，需要使用 XML 解析器逐个处理这些文档，然后调用 `ProjectRootElement.Create` 方法。Microsoft.Build 18.13.1 版本会将某些缺失的导入语句视为有效声明，并会直接显示属性组中的字面条件内容；该版本会因 MSB4067 错误拒绝处理 `<Project><NotAProject /></Project>` 这样的代码结构，也会因 MSB4066 错误拒绝使用 `xmlns="other"` 属性的代码。这两种输入都是格式正确的 XML 数据。[测试用例](../../../../tests/Eng.Tests/ReaderTests.cs)已经涵盖了所有可能导致的拒绝情况。

在一个测试项目中，添加一个包含 `Include="fixtures/Orders.csproj"` 的无条件 `EmbeddedResource` 项，然后查询 `dotnet msbuild Tests.csproj -getItem:EmbeddedResource,ProjectReference`；接着再添加一个具有相同 `Include` 的 `ProjectReference` 项，重复这一过程。SDK 11.0.101 将某个文件首先仅作为资源列出，随后又将其同时列入两个项目列表中。尽管有证据表明某个测试会消耗数据，但这并不能排除该测试与构建过程之间存在依赖关系的可能性。

## Python

在使用 uv 0.13.15 时，请在每个目录中执行 `uv version --offline --output-format json` 命令。根据 [Python 元数据规范](https://packaging.python.org/en/latest/specifications/pyproject-toml/)，项目元数据与工具设置是相互区分的；而 [uv 打包设置](https://docs.astral.sh/uv/concepts/projects/config/) 则用于控制软件在环境中的安装方式。

| 输入内容 | 结果 |
| --- | --- |
| 一个仅包含 `[tool.ruff]` 以及 `line-length = 88` 选项的 `pyproject.toml` 文件 | 出口 2 处没有 `[project]` 表格。 |
| 一个名为 `sample`、版本号为 `1.0.0` 的 `[project]` 表格 | 报告了 `sample` 和 `1.0.0` 版本。 |
| 添加 `[tool.uv]`，并设置 `package = false` | 相同的名称和版本。 |
| 将该文件复制到一个包含 `main.py` 文件的应用程序中，该文件会打印一条消息。 | 名称和版本都相同。执行 `uv run --offline --no-sync python main.py` 后，系统确实显示了相应的信息。 |

[根环境](../../../../../../pyproject.toml)也会被赋予一个名称，其[共享用途](../../../../../../repo/docs/01-governance/zh-Hans/repository-checks.md#repository-scripts)则说明了它的功能。仅通过版本信息，是无法区分这种用途与那些通过源代码编译后运行的应用程序之间的区别的。

在复制根配置文件和锁文件后，运行命令 [`uv workspace metadata`](https://docs.astral.sh/uv/reference/cli/#uv-workspace-metadata) 并添加参数 `--locked --offline --no-python-downloads --no-build --output-version 1`。执行该命令后，结果列表中会显示 `repository-automation` 作为虚拟工作区的成员。这种类型的观测结果需要使用锁文件进行记录；而发现功能也会覆盖那些没有使用锁文件的声明信息。

将根配置复制到空的检出目录中的 `Tools/pyproject.toml` 文件中。在 `[project.scripts]` 部分添加一个包含可执行函数 `main` 的文件 `sample.py`，并设置其脚本条目为 `sample = "sample:main"`。两次版本查询均返回 `repository-automation` 和 `0.0.0` 这两个版本信息。该示例程序能够从源代码成功运行，而且[模式](../../../../../../repo/verification/catalog/Catalog.pkl)也允许在 `Tools` 目录下进行注册操作。

为了验证删除这些元数据是否会影响现有的约束条件，可以复制不包含 `[project]` 以及 `tool.uv.package` 的配置文件，将 `.python-version` 设置为 `3.15`，然后在使用已缓存的包的情况下运行 `uv lock --offline` 命令。虽然实际选择了 Python 3.15.3，但锁的配置默认为 `>=3.15`；而 [仓库锁机制](../../../../../../uv.lock) 仍然会保持 `==3.15.*` 的要求。

## Node.js

使用 Node.js 26.13.1 和 pnpm 12.29.0 创建一个工作区，其 `pnpm-workspace.yaml` 文件应指定 `members/*` 作为成员范围。将该工作区的根目录命名为 `lab`，并将 `members/client` 目录下的成员命名为 `@example/client`。为这两个包的清单设置版本号为 `1.0.0`，并同时设置 `"private": true` 属性。在 `members/client/esm/` 目录下，将 `console.log(typeof require)` 代码放入 `check.js` 文件中，而 `package.json` 文件中则仅保留 `{"type":"module"}` 这一配置项。

运行 `node check.js` 时，输出结果是 `undefined`；将 `type` 更改为 `commonjs` 后，输出结果变为 `function`，这一结果与 [Node.js 模块的作用域](https://nodejs.org/api/packages.html#type) 一致。从根目录来看，[`pnpm list -r --depth -1 --json`](https://pnpm.io/cli/list) 列出了根目录及客户端的相关信息。那些嵌套在文件中的组件虽然不会被添加到工作区中，但它们确实会影响模块的加载过程。尽管用途不同，但这两个被列出的软件包却具有相同的私有属性设置。

## APM

[工作区测试](../../../../../../repo/tests/test_apm.py)会从[冻结的锁文件](../../../../../../apm.lock.yaml)中安装本地的软件包。每个独立的技能清单都会与其源代码进行逐字节比对。这些钩子包在部署配置时并不需要额外的项目清单。

对于一次性安装的 APM 1.0.0 版本，运行 `apm view --file .agents/skills/review-adr/SKILL.md` 命令。在该已部署的文件中添加一行内容，然后重复上述操作。文件中的文本会从匹配摘要格式变为修改后的格式，两次操作的执行结果均为 0。此外，该命令不支持 `--format json` 选项。[`apm audit --ci --format json`](https://microsoft.github.io/apm/reference/cli/audit/) 在检查安装情况后报告了被修改的路径，并以退出码 1 结束。对于无需安装即可执行的[本地查询](../../../02-architecture/zh-Hans/ownership.md#where-the-commands-diverge)，将查询到的字节与锁文件中相同路径下的摘要进行比对。

在一个没有 Git 远程仓库的一次性工作区中，每次进行修改后，请运行 `apm audit --ci --format json` 命令。

| 更改 | 观测结果 |
| --- | --- |
| 在 `.agents/skills/review-adr/apm.yml` 文件中添加一条评论。 | 由于该路径存在哈希值变化，审计失败。 |
| 恢复该文件，然后将这两个打包文件复制到该部署目录下方的新的 `copy/` 目录中。 | 审计通过。没有任何部署记录涉及到这些新文件。 |
| 将那个嵌套的副本强制添加到临时的 Git 索引中 | 审计仍然通过了。现在，`git ls-files --cached --others --exclude-standard` 命令已经能够显示清单内容了。 |

锁定完整性以及利用[原生发现机制](../../../03-requirements/zh-Hans/first-version.md#discovery)来解决不同类型的问题。后者即使在目录中通常存放被忽略的部署文件时，也必须检查那些被跟踪的新增文件。

如需进行单独控制，可先执行一次全新的冻结安装操作。在 `.agents/skills/review-adr/apm.yml` 文件的[部署记录](https://microsoft.github.io/apm/reference/lockfile-spec/)中，将 `active_owner` 的值保持为 `./scopes/review-adr/src/review-adr`。只需修改该路径下所列的声明内容，而该文件本身、其摘要值以及依赖项的哈希值副本均无需更改。

| 更改为 `owners` | `apm audit --ci` 的执行结果 |
| --- | --- |
| 在现有列表前添加 `./scopes/review-docs/src/review-docs` | 责任主体检查通过，但 `lockfile-mirror-consistent` 检查未通过：新增的责任主体的 `deployed_file_hashes` 列表中缺少该文件。 |
| 然后从该列表中删除 `./scopes/review-adr/src/review-adr`。 | APM 拒绝了该记录，因为其责任主体信息无效。 |

对于这种双用途场景，将两个[HYBRID 捆绑包](https://microsoft.github.io/apm/reference/package-types/)的副本分别放置在名为 `review-adr` 和 `review-docs` 的子目录中。在第一个清单文件中添加 `targets: [agent-skills]` 这一条目，并指定对 `../review-docs` 的本地依赖关系；再创建第三个以 `agent-skills` 为目标的使用方清单文件，该文件仅指定对 `../review-adr` 的本地依赖关系即可。为每个目录分别创建一个 Git 仓库，并设置一个临时的 `APM_HOME` 目录。首先在 `review-adr` 目录中运行 `apm install --no-frozen` 命令，然后再在使用方目录中执行相同的命令。第一次安装会部署 `review-docs` 文件包，而使用方目录则会同时收到这两个文件包。提供项目依赖关系与使用这些依赖关系是完全可以共存的。
