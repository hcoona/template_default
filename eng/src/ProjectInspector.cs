using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using System.Xml;
using System.Xml.Linq;
using Tomlyn;
using Tomlyn.Model;
using Tomlyn.Parsing;
using YamlDotNet.Core;
using YamlDotNet.RepresentationModel;

namespace Eng;

internal enum FileRole { Ordinary, Project, Configuration, Deployment, Unresolved }

internal sealed record Inspection(FileRole Role, string? Name = null, bool IsTest = false, Diagnostic? Error = null)
{
    public static Inspection Failed(Diagnostic reason) => new(FileRole.Unresolved, Error: reason);

    // A conclusive syntax error supplies no name. A failed read could mask one.
    public bool HidesIdentity => Error?.Code is "read-failed" or "unresolved-evidence" or "unsupported-format";
}

internal static partial class ProjectInspector
{
    private static readonly UTF8Encoding Utf8 = new(false, true);
    private static readonly Inspection Configuration = new(FileRole.Configuration);

    // Decode the declaration only after matching any deployment digest over
    // the original bytes. A UTF-8 signature is not part of the first key.
    private static string Decode(ReadOnlySpan<byte> bytes)
    {
        var bom = Encoding.UTF8.Preamble;
        return Utf8.GetString(bytes.StartsWith(bom) ? bytes[bom.Length..] : bytes);
    }

    public static bool Candidate(RepoPath path) => path.Name is "pyproject.toml" or "package.json" or "apm.yml"
        || path.Name.EndsWith(".csproj", StringComparison.OrdinalIgnoreCase);

    public static Inspection Inspect(RepoPath path, byte[] bytes, bool bundle = false,
        Func<RepoPath, byte[]?>? readSupportingFile = null)
    {
        try
        {
            return path.Name switch
            {
                "apm.yml" => Apm(path, Yaml(bytes), bundle),
                "pyproject.toml" => Python(path, Decode(bytes)),
                "package.json" => Node(path, bytes, readSupportingFile),
                _ when Candidate(path) => CSharp(path, bytes),
                _ => Inspection.Failed(new("unsupported-format", $"No inspector for '{path.Value}'.", path.Value)),
            };
        }
        catch (Exception ex) when (ex is JsonException or XmlException or TomlException or YamlException
            or InvalidDataException or DecoderFallbackException
            // System.Text.Json also decodes property names and string values
            // lazily. Unpaired surrogate escapes can fail at that point.
            || (path.Name == "package.json" && ex is InvalidOperationException))
        {
            return Inspection.Failed(new("invalid-declaration", $"Invalid '{path.Value}'. {ex.Message}", path.Value));
        }
    }

    private static Inspection Uncertain(RepoPath path) =>
        Inspection.Failed(new("unresolved-evidence", $"Cannot establish the role of '{path.Value}'.", path.Value));

    private static Inspection Project(string? name, bool isTest = false) =>
        new(FileRole.Project, string.IsNullOrWhiteSpace(name) ? null : name, isTest);

    private static Inspection CSharp(RepoPath path, byte[] bytes)
    {
        using var stream = new MemoryStream(bytes);
        using var reader = XmlReader.Create(stream, new XmlReaderSettings
        {
            DtdProcessing = DtdProcessing.Prohibit,
            XmlResolver = null,
        });
        var root = XDocument.Load(reader).Root!;
        if (root.Name.LocalName != "Project" ||
            root.Name.NamespaceName is not ("" or "http://schemas.microsoft.com/developer/msbuild/2003"))
        {
            throw new InvalidDataException("Expected an MSBuild Project root.");
        }

        static bool TestSdk(string? sdk) => sdk?.Split(';').Any(name =>
            name.Split('/')[0].Trim().Equals("MSTest.Sdk", StringComparison.OrdinalIgnoreCase)) == true;
        static bool Unconditional(XElement element) =>
            string.IsNullOrWhiteSpace((string?)element.Attribute("Condition"));

        XNamespace ns = root.Name.Namespace;
        var test = TestSdk((string?)root.Attribute("Sdk"))
            || root.Elements(ns + "Sdk").Any(s => Unconditional(s) && TestSdk((string?)s.Attribute("Name")))
            || root.Elements(ns + "PropertyGroup").Where(Unconditional)
                .SelectMany(g => g.Elements())
                .Any(p => p.Name.Namespace == ns && p.Name.LocalName.Equals("IsTestProject", StringComparison.OrdinalIgnoreCase)
                    && Unconditional(p) && p.Value.Trim().Equals("true", StringComparison.OrdinalIgnoreCase));
        return Project(Path.GetFileNameWithoutExtension(path.Name), test);
    }

    [GeneratedRegex(@"\A[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?\z")]
    private static partial Regex PythonName();

    [GeneratedRegex("[-_.]+")]
    private static partial Regex PythonSeparators();

    private static Inspection Python(RepoPath path, string text)
    {
        // TomlTable alone can silently accept duplicate keys (Tomlyn #149).
        SyntaxParser.ParseStrict(text, validate: true);
        var document = TomlSerializer.Deserialize<TomlTable>(text)!;
        var top = document.Keys.ToArray();
        if (!document.TryGetValue("project", out var value))
        {
            return top.Length > 0 && top.All(k => k is "tool" or "dependency-groups")
                ? Configuration : Uncertain(path);
        }

        if (value is not TomlTable project)
        {
            throw new InvalidDataException("Expected a [project] table.");
        }

        if (document.TryGetValue("tool", out var tools) && tools is TomlTable tool
            && tool.TryGetValue("uv", out var uvValue) && uvValue is TomlTable uv
            && uv.TryGetValue("package", out var package) && package is false
            && !uv.ContainsKey("build-backend") && tool.Keys.Any(k => k != "uv")
            && document.TryGetValue("dependency-groups", out var groups) && groups is TomlTable { Count: > 0 }
            && top.All(k => k is "project" or "tool" or "dependency-groups")
            && project.Keys.All(k => k is "name" or "version" or "requires-python"))
        {
            return Configuration;
        }

        if (!project.TryGetValue("name", out var name))
        {
            return Project(null);
        }

        if (name is not string id || !PythonName().IsMatch(id))
        {
            throw new InvalidDataException("Expected a valid Python distribution name.");
        }

        return Project(PythonSeparators().Replace(id, "-").ToLowerInvariant());
    }

    private static Inspection Node(RepoPath path, byte[] bytes, Func<RepoPath, byte[]?>? readSupportingFile)
    {
        using var json = JsonDocument.Parse(Decode(bytes), new JsonDocumentOptions { AllowDuplicateProperties = false });
        var root = json.RootElement;
        if (root.ValueKind != JsonValueKind.Object)
        {
            throw new InvalidDataException("Expected a package object.");
        }

        var fields = root.EnumerateObject().Select(p => p.Name).ToHashSet(StringComparer.Ordinal);
        string? name = null;
        if (root.TryGetProperty("name", out var id))
        {
            if (id.ValueKind != JsonValueKind.String)
            {
                throw new InvalidDataException("Expected a string package name.");
            }

            name = id.GetString();
        }

        if (fields.Overlaps(["exports", "bin", "main", "module", "types", "browser"]))
        {
            return Project(name);
        }

        if (root.TryGetProperty("private", out var privacy) && privacy.ValueKind == JsonValueKind.True
            && fields.IsSubsetOf(["name", "version", "private", "workspaces", "devDependencies",
                "packageManager", "engines", "scripts", "type"]))
        {
            if (root.TryGetProperty("workspaces", out var workspaces))
            {
                var members = workspaces.ValueKind == JsonValueKind.Object && workspaces.TryGetProperty("packages", out var packages)
                    ? packages : workspaces;
                if (members.ValueKind != JsonValueKind.Array || members.EnumerateArray().Any(item =>
                        item.ValueKind != JsonValueKind.String || string.IsNullOrWhiteSpace(item.GetString())))
                {
                    return Uncertain(path);
                }

                if (members.GetArrayLength() > 0)
                {
                    return Configuration;
                }
            }

            // pnpm can select members without duplicating them in package.json.
            var settings = path.Parent.Join("pnpm-workspace.yaml");
            try
            {
                if (readSupportingFile?.Invoke(settings) is { } data && SelectsMembers(data))
                {
                    return Configuration;
                }
            }
            catch (Exception ex) when (Paths.IsAccessError(ex) || ex is InvalidDataException or YamlException)
            {
                return Inspection.Failed(new("unresolved-evidence",
                    $"Cannot establish workspace membership from '{settings.Value}'. {ex.Message}", path.Value, [settings.Value]));
            }
        }

        if (name != null)
        {
            return Project(name);
        }

        return fields.Count > 0 && fields.IsSubsetOf(["type", "devDependencies", "packageManager", "engines"])
            ? Configuration : Uncertain(path);
    }

    private static bool SelectsMembers(byte[] bytes)
    {
        if (!Yaml(bytes).Children.TryGetValue("packages", out var node))
        {
            return false;
        }

        if (node is not YamlSequenceNode members || members.Children.Any(item =>
                item is not YamlScalarNode pattern || !IsString(pattern) || string.IsNullOrWhiteSpace(pattern.Value)))
        {
            throw new InvalidDataException("Expected a list of workspace member patterns.");
        }

        return members.Children.Count > 0;
    }

    internal static YamlMappingNode Yaml(byte[] bytes) => Yaml(Decode(bytes));

    private static YamlMappingNode Yaml(string text)
    {
        var stream = new YamlStream();
        stream.Load(new StringReader(text));
        if (stream.Documents.Count != 1 || stream.Documents[0].RootNode is not YamlMappingNode root)
        {
            throw new InvalidDataException("Expected one YAML mapping.");
        }

        return root;
    }

    // APM accepts plain Markdown in an agent source directory. Explicit
    // front matter can instead describe a document, even in a .agent.md file.
    internal static bool IsAgent(byte[] bytes)
    {
        using var lines = new StringReader(Decode(bytes));
        if (lines.ReadLine()?.TrimEnd() != "---")
        {
            return true;
        }

        var header = new StringBuilder();
        while (lines.ReadLine() is { } line)
        {
            if (line.TrimEnd() == "---")
            {
                var text = header.ToString();
                if (string.IsNullOrWhiteSpace(text))
                {
                    return true;
                }

                var fields = Yaml(text).Children;
                return fields.Count == 0 || fields.Keys.OfType<YamlScalarNode>().Any(key =>
                    key.Value is "allowed-tools" or "argument-hint" or "color" or "description"
                        or "input" or "mcp_servers" or "model" or "name" or "tools");
            }

            header.AppendLine(line);
        }

        return true;
    }

    // YamlScalarNode.Value exposes the text even for nulls and numbers.
    // APM treats these plain values as non-strings. Quoting is significant.
    [GeneratedRegex("""
        \A(?:
            ~ | null | Null | NULL | true | True | TRUE | false | False | FALSE |
            yes | Yes | YES | no | No | NO | on | On | ON | off | Off | OFF |
            # Plain integers include octal and base-60 notation.
            [-+]?(?:0b[01_]+ | 0x[0-9a-fA-F_]+ | 0[0-7_]* | [1-9][0-9_]*(?::[0-5]?[0-9])*) |
            [-+]?(?:[0-9][0-9_]*\.[0-9_]*(?:[eE][-+][0-9]+)? |
                [0-9][0-9_]*(?::[0-5]?[0-9])+\.[0-9_]* | \.(?:inf|Inf|INF)) |
            \.[0-9][0-9_]*(?:[eE][-+][0-9]+)? | \.(?:nan|NaN|NAN) |
            [0-9]{4}-[0-9]{2}-[0-9]{2} |
            [0-9]{4}-[0-9]{1,2}-[0-9]{1,2}[Tt \t]+[0-9]{1,2}:[0-9]{2}:[0-9]{2}
                (?:\.[0-9]*)?(?:[ \t]*(?:Z|[-+][0-9]{1,2}(?::[0-9]{2})?))?
        )\z
        """, RegexOptions.IgnorePatternWhitespace)]
    private static partial Regex NonStringName();

    private static bool IsString(YamlScalarNode scalar)
    {
        if (!scalar.Tag.IsEmpty)
        {
            return scalar.Tag == "tag:yaml.org,2002:str";
        }

        return scalar.Style != ScalarStyle.Plain || !NonStringName().IsMatch(scalar.Value ?? "");
    }

    private static Inspection Apm(RepoPath path, YamlMappingNode root, bool bundle)
    {
        if (root.AllNodes.Any(n => !n.Anchor.IsEmpty))
        {
            throw new InvalidDataException("APM manifests cannot use YAML anchors or aliases.");
        }

        if (!bundle)
        {
            return root.Children.ContainsKey("dependencies") || root.Children.ContainsKey("targets")
                ? Configuration : Uncertain(path);
        }

        if (!root.Children.TryGetValue("name", out var name))
        {
            return Project(null);
        }

        if (name is not YamlScalarNode scalar || !IsString(scalar))
        {
            throw new InvalidDataException("Expected a string APM package name.");
        }

        return Project(scalar.Value);
    }
}
