# 项目声明探针

> [中文目录](../../../../../../repo/docs/01-governance/zh-Hans/index.md) · [原文](../../../../verification/native-discovery.md) · [术语表](../../../../../../repo/docs/01-governance/zh-Hans/glossary.md) · 简体中文机器译本，请以原文为准。

这些观测结果用于 [ENG-002](../../../03-requirements/zh-Hans/first-version.md#project-declarations)。这些探针调用原生工具，而非 [CLI 验收用例](../first-version.md#candidate-evidence)。请从路径中的 [仓库工具](../../../../../../repo/docs/01-governance/zh-Hans/overview.md#local-checks) 开始，在每个新的临时目录中运行各探针。仅使用下方示例输入。发现过程必须保持候选项目未执行。

<a name="test-collection"></a>

## 测试用例集

[手动技能检查](../../../../../review-docs/docs/06-acceptance/zh-Hans/tests/README.md) 的责任主体没有可运行的测试文件。根目录的 [pytest 配置](../../../../../../pyproject.toml) 还指定了组件 `tests/` 之外的仓库验证范围。[pytest 搜索路径](https://docs.pytest.org/en/stable/reference/reference.html#confval-testpaths) 描述了用例的收集位置。

在一次性目录树中，为 `Unowned/tests/test_example.py` 添加一个模块级调用，在文件旁生成一个空标记文件。定义一个测试，若被调用则失败。将这些字节内容复制到 `Orders/tests/fixtures/tests/test_example.py`。在 `Orders/tests/` 中保留一个普通测试，并在 `conftest.py` 中设置 `collect_ignore = ["fixtures"]`。分别使用各参数运行 `pytest --collect-only -q`。

| 论点 | 使用 pytest 9.2.0 进行的观测结果 |
| --- | --- |
| `Orders/tests` | 仅普通用例，无需添加标记。 |
| `Unowned/tests` | 一个用例：在导入该模块时，系统生成了相应的标记文件。 |
| `Orders/tests/fixtures/tests` | 相同的测试夹具也被收集起来，并被创建了相应的标记文件。 |

没有任何测试体执行。仅收集操作就改变了检出目录。因此，[位置检查](../../../03-requirements/zh-Hans/first-version.md#test-locations) 采用静态观测结果。

## MSBuild

复制仓库中的[global.json](../../../../../../global.json)文件。在 `Orders/src/Orders.csproj` 中创建一个以 `net11.0` 为目标框架的简单 `Microsoft.NET.Sdk` 项目，并将其原封不动地复制到 `Orders/tests/fixtures/Orders.csproj` 中。在另外两个目录中，也使用相同的文件名创建内容分别为 `<Project />` 和 `<NotAProject/>` 的文件。然后从每个目录中运行以下命令。

```sh
dotnet msbuild Orders.csproj -getProperty:MSBuildProjectName
```

在使用 .NET SDK 11.0.101 时，前三个文件返回了 `Orders` 数据；但最后一个文件在处理过程中出现了 MSB4068 错误。[MSBuild 的根元素](https://learn.microsoft.com/en-us/visualstudio/msbuild/project-element-msbuild)能够识别出这些无效的文档文件，而名称解析过程也无法说明其中某个文件实际上是测试用例输入文件。

对于[只读检查](../../../05-design/zh-Hans/first-version.md#reading-the-checkout)，需使用 XML 读取器遍历每个文档，并将其传递给 `ProjectRootElement.Create` 方法。Microsoft.Build 18.13.1 会将缺失的导入语句视为有效声明，同时也会允许在属性组中直接使用字面条件。然而，该版本会以 MSB4067 错误拒绝 `<Project><NotAProject /></Project>` 这样的结构，也会以 MSB4066 错误拒绝带有 `xmlns="other"` 属性的 XML 文档。实际上，这两种输入都是格式正确的 XML。[相关测试用例](../../../../tests/Eng.Tests/ReaderTests.cs)已涵盖了这两种错误情况。

在测试项目中，添加一个无条件的 `EmbeddedResource` 项目项，其 `Include="fixtures/Orders.csproj"`。查询 `dotnet msbuild Tests.csproj -getItem:EmbeddedResource,ProjectReference`。添加一个具有相同 `Include` 的 `ProjectReference` 并重复上述操作。SDK 11.0.101 首先将该文件仅列为资源，随后在两个项目项列表中均列出。证据表明测试消耗数据并不能排除构建依赖关系。

## Python

在每个目录中使用 uv 0.13.15 运行 `uv version --offline --output-format json` 命令。[Python 元数据规范](https://packaging.python.org/en/latest/specifications/pyproject-toml/) 将项目元数据和工具设置区分开来，而 [uv 打包设置](https://docs.astral.sh/uv/concepts/projects/config/) 则用于控制环境中的安装过程。

| 输入 | 结果 |
| --- | --- |
| 一个仅包含 `[tool.ruff]` 以及 `line-length = 88` 设置的 `pyproject.toml` 文件 | 退出码为 2，且不存在 `[project]` 表。 |
| 包含名称 `sample` 和版本 `1.0.0` 的 `[project]` 表。 | 报告了 `sample` 和 `1.0.0`。 |
| 添加 `[tool.uv]`，并设置 `package = false` | 相同的名称和版本。 |
| 将该文件复制到某个包含 `main.py` 文件的应用程序中，该程序会输出一条消息。 | 名称与版本相同。执行 `uv run --offline --no-sync python main.py` 输出了该消息。 |

[根环境](../../../../../../pyproject.toml)也会被赋予一个名称，其[共享用途](../../../../../../repo/docs/01-governance/zh-Hans/repository-checks.md#repository-scripts)能够说明它的功能。仅通过版本信息，是无法区分这种用途与通过源代码编译运行的应用程序之间的区别的。

在根配置和锁定文件的副本中，运行 [`uv workspace metadata`](https://docs.astral.sh/uv/reference/cli/#uv-workspace-metadata)，参数为 `--locked --offline --no-python-downloads --no-build --output-version 1`。结果将 `repository-automation` 列为虚拟工作区成员。该观测结果需要锁定文件。发现机制也涵盖无锁定文件的声明。

将根配置复制到空检出目录中的 `Tools/pyproject.toml`。在 `[project.scripts]` 下添加 `sample.py`，包含一个可调用对象 `main` 以及脚本条目 `sample = "sample:main"`。两次版本查询均返回 `repository-automation` 和 `0.0.0`。示例从源代码运行，且 [模式](../../../../../../repo/verification/catalog/Catalog.pkl) 接受了在 `Tools` 处的注册。

为检查移除该元数据是否保留约束，复制不含 `[project]` 和 `tool.uv.package` 的根配置。将 `.python-version` 设为 `3.15`，并使用缓存的包运行 `uv lock --offline`。选中了 Python 3.15.3，但锁定默认值为 `>=3.15`；而 [仓库锁定](../../../../../../uv.lock) 保留 `==3.15.*`。

## Node.js

使用 Node.js 26.13.1 和 pnpm 12.29.0，创建一个工作区，其 `pnpm-workspace.yaml` 选择 `members/*`。将根命名为 `lab`，将 `members/client` 中的成员命名为 `@example/client`。为两个包声明文件设置版本 `1.0.0` 并配置 `"private": true`。在 `members/client/esm/` 下，将 `console.log(typeof require)` 放入 `check.js`，仅在 `package.json` 中包含 `{"type":"module"}`。

在该处运行 `node check.js` 输出 `undefined`。将 `type` 改为 `commonjs` 则输出 `function`，与 [Node.js 模块作用域](https://nodejs.org/api/packages.html#type) 一致。从根目录执行 [`pnpm list -r --depth -1 --json`](https://pnpm.io/cli/list) 列出根和客户端。嵌套文件影响了模块加载但未添加工作区成员。列出的两个包共享相同的私有标志，尽管用途不同。

## APM

[工作区测试](../../../../../../repo/tests/test_apm.py)会从[冻结的锁定文件](../../../../../../apm.lock.yaml)中安装本地的包。每个独立的技能声明文件都会与其源代码进行逐字节比对。钩子包在部署配置时无需额外的项目声明文件。

对于采用一次性安装方式部署的 APM 1.0.0 版本，运行 `apm view --file .agents/skills/review-adr/SKILL.md`。向该已部署的文件追加一行，然后重复操作。此时，文件内容发生变化，文本摘要也随之改变。两次调用均返回退出码 0。该命令拒绝了 `--format json` 参数。[`apm audit --ci --format json`](https://microsoft.github.io/apm/reference/cli/audit/) 在检查安装后报告了修改的路径，并返回退出码 1。对于无需安装的[本地查询](../../../02-architecture/zh-Hans/ownership.md#where-the-commands-diverge)，请将查询到的字节数据与锁文件中精确路径下的摘要进行比对。

在一个没有 Git 远程仓库的一次性工作区中，每次进行修改后，请运行 `apm audit --ci --format json` 命令。

| 变更 | 观测结果 |
| --- | --- |
| 在 `.agents/skills/review-adr/apm.yml` 文件中添加一条注释。 | 审计失败，该路径存在哈希漂移。 |
| 恢复该文件，并将这两个交付包文件复制到该部署目录下的新 `copy/` 文件夹中。 | 审计通过。没有部署记录包含这些新文件。 |
| 将该嵌套副本强制添加到 Git 索引中。 | 审计通过。`git ls-files --cached --others --exclude-standard` 现已包含其声明文件。 |

锁定完整性与[原生发现](../../../03-requirements/zh-Hans/first-version.md#discovery)方法能解决不同类型的问题。后者即使在目录中通常存放被忽略的部署文件时，也必须检查那些被跟踪的新增文件。

如需独立控制，请先执行一次冻结安装。在 `.agents/skills/review-adr/apm.yml` 的 [部署记录](https://microsoft.github.io/apm/reference/lockfile-spec/) 中，将 `active_owner` 设置为 `./scopes/review-adr/src/review-adr`，仅修改该路径下的主张列表，保持文件内容、其摘要值以及依赖项中的哈希副本不变。

| 对 `owners` 的变更 | `apm audit --ci` 的结果 |
| --- | --- |
| 在现有列表前添加 `./scopes/review-docs/src/review-docs` | 责任主体检查通过，但 `lockfile-mirror-consistent` 检查失败：新增责任主体的 `deployed_file_hashes` 中缺少该文件。 |
| 然后从该列表中删除 `./scopes/review-adr/src/review-adr`。 | APM 拒绝该记录，因其包含无效的责任主体。 |

对于双用途用例，将两个 [HYBRID 交付包](https://microsoft.github.io/apm/reference/package-types/) 的副本分别置于名为 `review-adr` 和 `review-docs` 的兄弟目录中。在第一个声明文件中添加 `targets: [agent-skills]` 以及对 `../review-docs` 的本地依赖；再创建一个以 `agent-skills` 为目标、仅依赖 `../review-adr` 的第三个兄弟消费者。为每个目录使用独立的 Git 仓库，并设置临时的 `APM_HOME`。首先在 `review-adr` 中运行 `apm install --no-frozen`，随后在消费者中运行。首次安装会部署 `review-docs`，消费者将同时获取两个交付包。提供项目的角色可与消费依赖的角色共存。
