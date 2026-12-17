using System.Text;

namespace Eng;

internal sealed record Local(Location Query, Inspection File, Location? Suite, string[] Guidance, Diagnostic[] Gaps);
internal sealed record Inventory(Dictionary<RepoPath, Inspection> Files, Diagnostic[] Problems, bool Enumerated);

internal sealed class Checkout(string root, string caller, RunProcess run, IFiles files)
{
    private static readonly UTF8Encoding Utf8 = new(false, true);
    private readonly Paths paths = new(root, files);
    private readonly Dictionary<RepoPath, Inspection> observations = [];
    private Deployments? deployments;

    public string Root => root;
    private Deployments Lock => deployments ??= Deployments.Load(paths);

    public static async Task<Checkout> OpenAsync(string cwd, RunProcess run, IFiles files)
    {
        var git = await run(cwd, "git", "rev-parse", "--show-toplevel");
        if (git.ExitCode != 0)
        {
            throw new InvalidDataException($"Cannot identify the Git worktree. {git.Error}");
        }

        var path = Utf8.GetString(git.Output);
        if (path.EndsWith('\n'))
        {
            path = path[..^1];
        }

        if (!Path.IsPathFullyQualified(path) || path.Contains('\0'))
        {
            throw new InvalidDataException("Git did not supply an absolute worktree path.");
        }

        return new(Path.GetFullPath(path), cwd, run, files);
    }

    public Dictionary<RepoPath, Inspection> ReadClaims(Registrations catalog) =>
        catalog.Scopes.Select(s => s.PrimaryFile).OfType<RepoPath>().Distinct()
            .ToDictionary(path => path, path => Inspect(paths.Resolve(path).ForRegistration(path), registered: true));

    private Inspection Inspect(Location file, bool registered)
    {
        if (file.Error is { } error)
        {
            return Inspection.Failed(error);
        }

        var path = file.Path;
        if (file.Directory)
        {
            return registered
                ? Inspection.Failed(new("invalid-declaration", "Expected a project file, found a directory.", path.Value))
                : new(FileRole.Ordinary);
        }

        if (observations.TryGetValue(path, out var observation))
        {
            return observation;
        }

        try
        {
            if (Lock.Error is { } failure)
            {
                return Inspection.Failed(failure);
            }

            if (!registered && !ProjectInspector.Candidate(path) && !Lock.Contains(path))
            {
                return new(FileRole.Ordinary);
            }

            var bytes = paths.Read(file);
            var copy = Lock.Match(path, bytes);
            if (copy?.Error != null)
            {
                return copy;
            }

            var bundle = false;
            if (path.Name == "apm.yml")
            {
                try
                {
                    bundle = Lock.HasBundle(paths, path.Parent);
                }
                catch (Exception ex) when (Paths.IsAccessError(ex) || ex is InvalidDataException or YamlDotNet.Core.YamlException)
                {
                    return Inspection.Failed(new("unresolved-evidence", $"Cannot establish the APM bundle. {ex.Message}", path.Value));
                }

                if (copy != null && bundle)
                {
                    return Inspection.Failed(new("unresolved-evidence",
                        "An authored bundle also uses this deployed manifest.", path.Value));
                }
            }

            return observations[path] = copy ?? ProjectInspector.Inspect(path, bytes, bundle, ReadSupportingFile);
        }
        catch (Exception ex) when (Paths.IsAccessError(ex))
        {
            return Inspection.Failed(Paths.ReadFailure(path, ex));
        }
    }

    private byte[]? ReadSupportingFile(RepoPath path)
    {
        var file = paths.Resolve(path);
        if (file.Missing)
        {
            return null;
        }

        if (file.Error != null || file.Directory)
        {
            throw new IOException(file.Error?.Message ?? "Expected a file.");
        }

        var bytes = paths.Read(file);
        if (Lock.Match(file.Path, bytes)?.Error is { } mismatch)
        {
            throw new InvalidDataException(mismatch.Message);
        }

        return bytes;
    }

    // An incorrectly cased registration can still refer to the queried
    // directory. Never fall back past it. A distinct sibling on a
    // case-sensitive filesystem does not establish that boundary.
    private Diagnostic? BoundaryMismatch(Registrations catalog, RepoPath directory, Scope? owner)
    {
        foreach (var ancestor in directory.Ancestors().TakeWhile(p => p != owner?.Root))
        {
            foreach (var scope in catalog.RootsIgnoringCase[ancestor.Value])
            {
                var resolved = paths.Resolve(scope.Root);
                if (resolved.Path == ancestor)
                {
                    return resolved.ForRegistration(scope.Root).Error;
                }
            }
        }

        return null;
    }

    public Local ReadLocal(Registrations catalog, string argument)
    {
        var query = paths.Query(caller, argument);
        var file = Inspect(query, catalog.Projects.Contains(query.Path));
        if (file.Error != null)
        {
            return new(query, file, null, [], []);
        }

        var directory = query.Container;
        var owner = catalog.Boundary(directory);
        Location? suite = null;
        if (file.Role is FileRole.Ordinary or FileRole.Project)
        {
            if (BoundaryMismatch(catalog, directory, owner) is { } mismatch)
            {
                return new(query, Inspection.Failed(mismatch), null, [], []);
            }

            suite = owner == null ? null : paths.DirectoryAt(owner.Root.Suite);
        }

        var guidance = new List<string>();
        var gaps = new List<Diagnostic>();

        void AddGuidance(RepoPath path)
        {
            var found = paths.Resolve(path);
            if (found.Missing)
            {
                return;
            }

            try
            {
                if (found.Error != null || found.Directory)
                {
                    throw new IOException(found.Error?.Message ?? "Expected a file.");
                }

                var copy = Lock.Match(found.Path, paths.Read(found));
                if (copy == null)
                {
                    guidance.Add(found.Path.Value);
                }
                else if (copy.Error != null)
                {
                    throw new IOException(copy.Error.Message);
                }
            }
            catch (Exception ex) when (Paths.IsAccessError(ex))
            {
                gaps.Add(new("guidance-unavailable", $"Cannot establish guidance. {ex.Message}", path.Value));
            }
        }

        foreach (var ancestor in directory.Ancestors().Reverse())
        {
            AddGuidance(ancestor.Join("AGENTS.md"));
        }

        if (suite is { Error: null } && suite.Path.Contains(directory))
        {
            AddGuidance(suite.Path.Join("README.md"));
        }

        return new(query, file, suite, guidance.ToArray(), gaps.ToArray());
    }

    public async Task<Inventory> ReadInventoryAsync(Registrations catalog)
    {
        var git = await run(root, "git", "ls-files", "-z", "--cached", "--others", "--exclude-standard");
        var problems = new List<Diagnostic>();
        var candidates = catalog.Projects.Select(group => group.Key).ToHashSet();
        if (git.ExitCode != 0 || git.Error.Length > 0)
        {
            problems.Add(new("incomplete-scan", $"Git could not confirm coverage. {git.Error}".TrimEnd(),
                ScanScope(git.Error)));
        }

        CollectNames(git.Output, candidates, problems);
        foreach (var scope in catalog.Scopes)
        {
            var owner = paths.DirectoryAt(scope.Root).ForRegistration(scope.Root);
            if (owner.Error != null)
            {
                problems.Add(owner.Error);
                continue;
            }

            var suite = paths.DirectoryAt(scope.Root.Suite);
            if (!suite.Missing && suite.Error != null)
            {
                problems.Add(suite.Error);
            }
        }

        var inspected = new Dictionary<RepoPath, Inspection>();
        foreach (var path in candidates)
        {
            var file = paths.Resolve(path);
            // A failed path lookup cannot establish presence. A failure to
            // read a file after resolving its path still proves it exists.
            if (file.Error is { Code: "read-failed" } gap)
            {
                problems.Add(new("incomplete-scan", "Cannot establish which project files are present.", gap.Path));
            }

            var registered = catalog.Projects.Contains(path);
            if (file.Missing && !registered)
            {
                continue;
            }

            inspected[path] = Inspect(registered ? file.ForRegistration(path) : file, registered);
        }

        var enumerated = !problems.Any(p => p.Code == "incomplete-scan");
        return new(inspected, problems.ToArray(), enumerated);
    }

    private static string ScanScope(string warning)
    {
        // A warning already prevents success, regardless of locale. Narrow
        // the diagnostic only when Git identifies one relative directory.
        const string prefix = "warning: could not open directory '";
        if (warning.StartsWith(prefix, StringComparison.Ordinal) && !warning.Contains('\n'))
        {
            var end = warning.LastIndexOf("/'", StringComparison.Ordinal);
            if (end > prefix.Length)
            {
                var path = warning[prefix.Length..end];
                if (path.Split('/').All(segment => segment is not ("" or "." or "..")))
                {
                    return path;
                }
            }
        }

        return ".";
    }

    private static void CollectNames(ReadOnlySpan<byte> bytes, HashSet<RepoPath> candidates, List<Diagnostic> problems)
    {
        while (!bytes.IsEmpty)
        {
            var end = bytes.IndexOf((byte)0);
            if (end < 0)
            {
                problems.Add(new("incomplete-scan", "Git returned a truncated path.", "."));
                break;
            }

            try
            {
                var name = Utf8.GetString(bytes[..end]);
                if (name.Split('/').Any(part => part is "" or "." or "..")
                    || (OperatingSystem.IsWindows() && name.Contains('\\')))
                {
                    problems.Add(new("incomplete-scan", "Git returned an invalid relative path.", "."));
                }
                else if (ProjectInspector.Candidate(new(name)))
                {
                    candidates.Add(new(name));
                }
            }
            catch (DecoderFallbackException)
            {
                problems.Add(new("incomplete-scan", "Git returned a path that is not valid UTF-8.", "."));
            }

            bytes = bytes[(end + 1)..];
        }
    }
}
