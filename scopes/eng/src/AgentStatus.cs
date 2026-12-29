namespace Eng;

internal sealed record ManualItem(string Owner, string Id, string Reason);

internal sealed record ReviewObservation(string State);

internal sealed record CompletionInfo(string Base, string Head, bool Dirty, int ChangedPaths, string State,
    string[] Steps, ReviewItem[] Affected, string[] Unknowns, ManualItem[] Manual, JobReference Job,
    ReviewObservation Review);

internal static class AgentStatus
{
    internal static async Task<(string Root, GitChanges Git)> OpenAsync()
    {
        var checkout = await Checkout.OpenAsync(Environment.CurrentDirectory, ProcessRunner.RunAsync,
            new Disk(), rejectWarnings: true);
        return (checkout.Root, new GitChanges(checkout.Root, ProcessRunner.RunAsync));
    }

    private static Result Unavailable() =>
        Result.Error(new("completion-unavailable", "Cannot confirm the local comparison."));

    internal static async Task<Result> RunAsync(string revision, ReportCheck? report = null)
    {
        try
        {
            var (root, git) = await OpenAsync();
            var basis = await git.Pin(revision);
            var work = await git.ObserveAsync();
            var result = await InspectAsync(root, git, basis, work, report);
            return basis == await git.Pin(revision) ? result : Unavailable();
        }
        catch (Exception ex) when (AgentFiles.Unavailable(ex))
        {
            return Unavailable();
        }
    }

    // ENG-015. Reuse the full planning operation, never invoke the runner
    // or infer that a matching case list constitutes a passing decision.
    private static async Task<Result> InspectAsync(string root, GitChanges git, string basis,
        WorkState work, ReportCheck? report)
    {
        var result = await Program.RunAsync(null, root, ProcessRunner.RunAsync, new Disk(),
            documents: TraceReader.ReadAsync, planning: new(basis, Full: true));
        if (result.Impact is not { } impact || result.Plan is not { } plan || result.Trace is not { } trace)
        {
            return new([.. result.Diagnostics, .. Unavailable().Diagnostics]);
        }
        var job = report == null ? new JobReference("not-observed")
            : await report.CorrelateAsync(git, basis, work, result);
        var diagnostics = new List<Diagnostic>(result.Diagnostics);
        if (report != null)
        {
            if (job.State != "matched")
                diagnostics.Add(new("job-" + job.State,
                    "Cannot match the report to the requested attempt and current checkout."));
            if (job.Failures is { Length: > 0 })
                diagnostics.Add(new("checks-failed", "The observed attempt has failures."));
            if (job.Gaps is { Length: > 0 })
                diagnostics.Add(new("evidence-incomplete", "The observed attempt has gaps."));
        }

        var manual = trace.Requirements.Select(r => r.Declaration).Where(r => r.Manual != null)
            .Select(r => new ManualItem(r.Owner, r.Id, r.Manual!));
        if (impact.Subject.Checkout != work.Head || work != await git.ObserveAsync())
        {
            return Unavailable();
        }
        var paths = impact.Changes.Select(c => c.Path).Union(impact.Pending ?? [], StringComparer.Ordinal).Count();
        var state = work.Head == basis && !work.Dirty && paths == 0 ? "idle" : "changed";
        return new([.. diagnostics], Completion: new(basis, work.Head, work.Dirty, paths,
            state, [.. plan.Steps.Keys], impact.Current.Requirements, impact.Unknowns, [.. manual], job, new("not-observed")));
    }
}
