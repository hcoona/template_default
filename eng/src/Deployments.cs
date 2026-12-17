using System.Security.Cryptography;
using System.Text;
using YamlDotNet.Core;
using YamlDotNet.RepresentationModel;

namespace Eng;

// APM owns lock validation. Only exact project-relative file records can
// establish a deployment. Directory entries never exempt a subtree.
internal sealed class Deployments
{
    private readonly Dictionary<RepoPath, string?> records = [];
    public Diagnostic? Error { get; private set; }

    public bool Contains(RepoPath path) => records.ContainsKey(path);

    public static Deployments Load(Paths paths)
    {
        var result = new Deployments();
        var file = paths.Resolve(new("apm.lock.yaml"));
        if (file.Missing)
        {
            return result;
        }

        try
        {
            if (file.Error is not null || file.Directory)
            {
                throw new InvalidDataException(file.Error?.Message ?? "Expected a lock file.");
            }

            var root = ProjectInspector.Yaml(paths.Read(file));
            if (!root.Children.TryGetValue("deployments", out var node))
            {
                return result;
            }

            if (node is not YamlSequenceNode deployments)
            {
                throw new InvalidDataException("Expected a deployments sequence.");
            }

            foreach (var item in deployments.Children)
            {
                if (item is not YamlMappingNode entry)
                {
                    throw new InvalidDataException("Expected a deployment record.");
                }

                if (Field(entry, "kind") != "project-relative")
                {
                    continue;
                }

                var path = Field(entry, "value");
                if (string.IsNullOrWhiteSpace(path) || !result.records.TryAdd(new(path), Field(entry, "content_hash")))
                {
                    throw new InvalidDataException("Missing or repeated deployment path.");
                }
            }
        }
        catch (Exception ex) when (Paths.IsAccessError(ex) || ex is InvalidDataException or YamlException or DecoderFallbackException)
        {
            result.Error = new("unresolved-evidence", $"Cannot read APM deployment records. {ex.Message}", file.Path.Value);
        }

        return result;
    }

    private static string? Field(YamlMappingNode entry, string name) =>
        entry.Children.TryGetValue(name, out var node) && node is YamlScalarNode scalar ? scalar.Value : null;

    // Only the package's own authored files establish a bundle. A directory
    // marker in the lock says nothing about unrecorded children.
    public bool HasBundle(Paths paths, RepoPath parent)
    {
        bool Authored(Location file, bool agent = false)
        {
            if (file.Missing || file.Directory)
            {
                return false;
            }

            if (file.Error is { } error)
            {
                throw new IOException(error.Message);
            }

            if (!Contains(file.Path))
            {
                return !agent || ProjectInspector.IsAgent(paths.Read(file));
            }

            if (Match(file.Path, paths.Read(file))?.Error is { } mismatch)
            {
                throw new InvalidDataException($"{file.Path.Value}. {mismatch.Message}");
            }

            return false;
        }

        bool HasPrimitive(RepoPath folder, string suffix, bool recursive = false, bool agent = false)
        {
            var pending = new Stack<RepoPath>();
            pending.Push(folder);
            while (pending.TryPop(out var directory))
            {
                foreach (var path in paths.Children(directory))
                {
                    var matches = path.Name.EndsWith(suffix, StringComparison.Ordinal);
                    if (!recursive && !matches)
                    {
                        continue;
                    }

                    var file = paths.Resolve(path);
                    if (file.Error is { } error)
                    {
                        throw new IOException(error.Message);
                    }

                    if (recursive && file.Directory)
                    {
                        pending.Push(file.Path);
                    }
                    else if (matches && Authored(file, agent))
                    {
                        return true;
                    }
                }
            }

            return false;
        }

        var primitives = parent.Join(".apm");
        // APM can compile nested instructions locally even when installing
        // the package would not copy them into another workspace.
        if (Authored(paths.Resolve(parent.Join("SKILL.md")))
            || HasPrimitive(parent, ".agent.md", agent: true)
            || HasPrimitive(parent, ".prompt.md")
            || HasPrimitive(parent, ".instructions.md")
            || HasPrimitive(parent.Join("hooks"), ".json")
            || HasPrimitive(primitives.Join("hooks"), ".json")
            || HasPrimitive(primitives.Join("prompts"), ".prompt.md")
            || HasPrimitive(primitives.Join("instructions"), ".instructions.md", recursive: true)
            || HasPrimitive(primitives.Join("agents"), ".md", recursive: true, agent: true))
        {
            return true;
        }

        foreach (var skill in paths.Children(primitives.Join("skills")).Concat(paths.Children(parent.Join("skills"))))
        {
            var location = paths.Resolve(skill);
            if (location.Error is { } error)
            {
                throw new IOException(error.Message);
            }

            if (location.Directory && Authored(paths.Resolve(skill.Join("SKILL.md"))))
            {
                return true;
            }
        }

        return false;
    }

    public Inspection? Match(RepoPath path, byte[] bytes)
    {
        if (Error != null)
        {
            return Inspection.Failed(Error);
        }

        if (!records.TryGetValue(path, out var expected))
        {
            return null;
        }

        var actual = "sha256:" + Convert.ToHexStringLower(SHA256.HashData(bytes));
        return actual == expected ? new(FileRole.Deployment)
            : Inspection.Failed(new("unresolved-evidence", "APM deployment digest is missing or differs from the file.",
                path.Value, ["apm.lock.yaml"]));
    }
}
