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

    public static bool Candidate(RepoPath path) => path.Name is "pyproject.toml" or "package.json" or "apm.yml"
        || path.Name.EndsWith(".csproj", StringComparison.OrdinalIgnoreCase);

    public static Inspection Inspect(RepoPath path, byte[] bytes, bool bundle = false)
    {
        try
        {
            return path.Name switch
            {
                "apm.yml" => Apm(path, Yaml(bytes), bundle),
                "pyproject.toml" => Python(path, Utf8.GetString(bytes)),
                "package.json" => Node(path, bytes),
                _ when Candidate(path) => CSharp(path, bytes),
                _ => Inspection.Failed(new("unsupported-format", $"No inspector for '{path.Value}'.", path.Value)),
            };
        }
        catch (Exception ex) when (ex is JsonException or XmlException or TomlException or YamlException
            or InvalidDataException or DecoderFallbackException)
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
                .SelectMany(g => g.Elements(ns + "IsTestProject"))
                .Any(p => Unconditional(p) && p.Value.Trim().Equals("true", StringComparison.OrdinalIgnoreCase));
        return Project(Path.GetFileNameWithoutExtension(path.Name), test);
    }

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

        if (name is not string id)
        {
            throw new InvalidDataException("Expected a string project name.");
        }

        return Project(PythonSeparators().Replace(id, "-").ToLowerInvariant());
    }

    private static Inspection Node(RepoPath path, byte[] bytes)
    {
        using var json = JsonDocument.Parse(bytes, new JsonDocumentOptions { AllowDuplicateProperties = false });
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
            && root.TryGetProperty("workspaces", out var workspaces)
            && workspaces.ValueKind is JsonValueKind.Array or JsonValueKind.Object
            && fields.IsSubsetOf(["name", "version", "private", "workspaces", "devDependencies",
                "packageManager", "engines", "scripts", "type"]))
        {
            return Configuration;
        }

        if (name != null)
        {
            return Project(name);
        }

        return fields.Count > 0 && fields.IsSubsetOf(["type", "devDependencies", "packageManager", "engines"])
            ? Configuration : Uncertain(path);
    }

    internal static YamlMappingNode Yaml(byte[] bytes)
    {
        var stream = new YamlStream();
        stream.Load(new StringReader(Utf8.GetString(bytes)));
        if (stream.Documents.Count != 1 || stream.Documents[0].RootNode is not YamlMappingNode root)
        {
            throw new InvalidDataException("Expected one YAML mapping.");
        }

        return root;
    }

    private static Inspection Apm(RepoPath path, YamlMappingNode root, bool bundle)
    {
        if (!bundle)
        {
            return root.Children.ContainsKey("dependencies") || root.Children.ContainsKey("targets")
                ? Configuration : Uncertain(path);
        }

        if (!root.Children.TryGetValue("name", out var name))
        {
            return Project(null);
        }

        return name is YamlScalarNode scalar ? Project(scalar.Value)
            : throw new InvalidDataException("Expected a scalar APM package name.");
    }
}
