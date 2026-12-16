namespace Eng;

internal sealed class Ownership
{
    private readonly Registrations catalog;
    private readonly IReadOnlyDictionary<RepoPath, Inspection> primaries;
    private readonly Dictionary<Scope, List<Diagnostic>> conflicts = [];
    private readonly Dictionary<Scope, List<Scope>> suiteConflicts = [];

    public Ownership(Registrations catalog, IReadOnlyDictionary<RepoPath, Inspection> primaries)
    {
        this.catalog = catalog;
        this.primaries = primaries;

        foreach (var scope in catalog.Scopes)
        {
            conflicts[scope] = [];
            suiteConflicts[scope] = [];
        }

        IndexCollisions(catalog.Scopes, s => s.Root.Value, "root-conflict");
        IndexCollisions(catalog.Scopes.Where(s => Id(s) != null), s => Id(s)!, "identity-conflict");

        // Conflicting declarations are still boundaries. Never search again
        // for a healthier ancestor after choosing the deepest root.
        var roots = catalog.Scopes.ToLookup(s => s.Root.Value, StringComparer.OrdinalIgnoreCase);
        foreach (var child in catalog.Scopes)
        {
            foreach (var ancestor in child.Root.Parent.Ancestors())
            {
                foreach (var parent in roots[ancestor.Value])
                {
                    if (parent.Root.Suite.Contains(child.Root, StringComparison.OrdinalIgnoreCase))
                    {
                        suiteConflicts[parent].Add(child);
                        conflicts[child].Add(new("root-conflict", $"{child} is inside the test tree of {parent}.",
                            child.Root.Value, [parent.Root.Value]));
                    }
                }
            }

            if (child.Primary != null)
            {
                var mismatches = catalog.Parents(child)
                    .Where(parent => (parent.Primary == null ? parent : parent.Group) != child.Group)
                    .ToArray();
                if (mismatches.Length > 0)
                {
                    conflicts[child].Add(new("invalid-membership",
                        $"{child} does not share the membership of {string.Join(", ", mismatches.AsEnumerable())}.",
                        child.Root.Value, mismatches.Select(s => s.Root.Value).ToArray()));
                }
            }
        }
    }

    private string? Id(Scope scope) => scope.PrimaryFile is { } path ? primaries[path].Name : null;

    private void IndexCollisions(IEnumerable<Scope> scopes, Func<Scope, string> key, string code)
    {
        foreach (var group in scopes.GroupBy(key, StringComparer.OrdinalIgnoreCase))
        {
            var claims = group.ToArray();
            if (claims.Length < 2)
            {
                continue;
            }

            var message = $"Competing claims for '{group.Key}' by {string.Join(", ", claims.AsEnumerable())}.";
            foreach (var scope in claims)
            {
                conflicts[scope].Add(new(code, message, scope.Root.Value,
                    claims.Where(other => other != scope).Select(other => other.Root.Value).ToArray()));
            }
        }
    }

    private IEnumerable<Diagnostic> CheckRegistration(RepoPath path, Inspection file, Scope? boundary)
    {
        var registrations = catalog.Projects[path].ToArray();
        if (file.Role == FileRole.Project && registrations.Length == 0)
        {
            yield return new("unregistered-project", $"Project '{path.Value}' has no registration.", path.Value);
        }

        if (registrations.Length > 1)
        {
            var names = string.Join(", ", registrations.Select(p => p.Owner));
            yield return new("registration-conflict", $"Multiple registrations by {names}.", path.Value,
                registrations.Select(p => p.Owner.Root.Value).ToArray());
        }

        foreach (var claim in registrations)
        {
            if (file.Role is FileRole.Configuration or FileRole.Deployment)
            {
                yield return new("registration-conflict", $"{claim.Owner} registered a {file.Role} file as a project.",
                    path.Value, [claim.Owner.Root.Value]);
            }

            if (claim.Owner != boundary)
            {
                yield return new("misplaced-project", $"Claim by {claim.Owner} crosses the boundary of {boundary}.",
                    path.Value, boundary is null ? [claim.Owner.Root.Value] : [claim.Owner.Root.Value, boundary.Root.Value]);
            }
        }

        if (file.IsTest && (boundary == null || !boundary.Root.Suite.Contains(path.Parent)))
        {
            yield return new("misplaced-project", "An explicit test project must be in its owner's direct tests/ tree.",
                path.Value);
        }
    }

    public Result Context(Local local)
    {
        if (local.File.Error is { } error)
        {
            return Result.Error(error);
        }

        var path = local.Query.Path;
        if (local.File.Role is FileRole.Configuration or FileRole.Deployment)
        {
            var role = local.File.Role == FileRole.Configuration ? "configuration" : "deployment";
            return new(local.Gaps, new(path.Value, role, local.Guidance));
        }

        var owner = catalog.Boundary(local.Query.Container);
        var problems = primaries.Values.Where(f => f.HidesIdentity).Select(f => f.Error!).ToList();
        if (local.File.Role == FileRole.Project)
        {
            problems.AddRange(CheckRegistration(path, local.File, owner));
        }

        if (owner == null)
        {
            problems.Add(new("no-owner", "No registered owner encloses this path.", path.Value));
            return new(problems.ToArray());
        }

        problems.AddRange(conflicts[owner]);
        if (owner.PrimaryFile is { } primary && Id(owner) == null)
        {
            problems.Add(primaries[primary].Error ?? MissingIdentity(owner, primary));
        }

        if (problems.Count > 0)
        {
            return new(problems.Distinct().ToArray());
        }

        // Only optional context can be incomplete past this point.
        problems.AddRange(local.Gaps);
        string? tests = null;
        if (suiteConflicts[owner].Count != 0)
        {
            problems.Add(new("test-root-unavailable", $"Another owner claims part of the test tree of {owner}.",
                owner.Root.Suite.Value, suiteConflicts[owner].Select(s => s.Root.Value).ToArray()));
        }
        else if (local.Suite is { Error: null } suite)
        {
            tests = suite.Path.Value;
        }
        else if (local.Suite is { Missing: false, Error: { } cause })
        {
            problems.Add(new("test-root-unavailable", cause.Message, cause.Path));
        }

        var project = local.File.Role == FileRole.Project ? catalog.Projects[path].Single() : null;
        var context = new ContextInfo(path.Value, "owned", local.Guidance,
            new(owner.Kind, owner.Root.Value, Id(owner), owner.Primary),
            project == null ? null : new(project.ProjectPath, project.Primary), tests);
        return new(problems.ToArray(), context);
    }

    private static Diagnostic MissingIdentity(Scope owner, RepoPath primary) =>
        new("missing-identity", $"The primary project of {owner} supplies no Component ID.", primary.Value);

    public Result Verify(Inventory inventory)
    {
        var problems = new List<Diagnostic>(inventory.Problems);
        foreach (var scope in catalog.Scopes)
        {
            problems.AddRange(conflicts[scope]);
            if (scope.PrimaryFile is { } primary && primaries[primary] is { Error: null, Name: null })
            {
                problems.Add(MissingIdentity(scope, primary));
            }
        }

        foreach (var (path, file) in inventory.Files)
        {
            if (file.Error is { } error)
            {
                if (error.Code != "missing-path" || inventory.Enumerated)
                {
                    problems.Add(error);
                }
            }

            problems.AddRange(CheckRegistration(path, file, catalog.Boundary(path.Parent)));
        }

        return new(problems.Distinct().ToArray());
    }
}
