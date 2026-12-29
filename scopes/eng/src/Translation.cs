using System.Net.Http.Json;
using System.Net.Sockets;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;

namespace Eng;

internal static class Translation
{
    private const string Format = "zh-Hans-v1";

    public static async Task<Result> RunAsync(string[] args)
    {
        try
        {
            string cwd = Environment.CurrentDirectory;
            var checkout = await Checkout.OpenAsync(cwd, ProcessRunner.RunAsync, new Disk(), rejectWarnings: true);
            if (checkout.Root != cwd)
                throw new InvalidDataException("Run eng translate at the worktree root.");
            var paths = new Paths(cwd, new Disk());
            var git = await ProcessRunner.RunAsync(cwd, "git", "ls-files", "-co", "--exclude-standard", "-z");
            if (git.ExitCode != 0 || git.Error.Length != 0)
                throw new InvalidDataException($"Cannot enumerate documentation. {git.Error}");

            var utf8 = new UTF8Encoding(false, true);
            var destinations = new Dictionary<string, string>();
            foreach (var name in utf8.GetString(git.Output).Split('\0', StringSplitOptions.RemoveEmptyEntries)
                .Distinct().Order(StringComparer.Ordinal))
            {
                if (TranslationPage.Destination(name) is { } target) destinations.Add(name, target);
            }
            if (destinations.Values.Distinct(StringComparer.OrdinalIgnoreCase).Count() != destinations.Count)
                throw new InvalidDataException("Multiple source documents map to the same translation.");

            var phase = args[0];
            var selection = args.ElementAtOrDefault(phase == "plan" ? 1 : 2);
            var selected = destinations.Keys.Where(path => selection == null || path == selection).ToArray();
            if (selected.Length == 0)
                throw new InvalidDataException($"No matching English documentation: {selection ?? "(all)"}");

            var inputs = new Dictionary<string, string>();
            string Read(string name)
            {
                var location = paths.Resolve(new RepoPath(name));
                if (location.Error != null || location.Directory)
                    throw new InvalidDataException($"Cannot read {name}: {location.Error?.Message}");
                var bytes = File.ReadAllBytes(name);
                inputs.Add(name, Convert.ToHexString(SHA256.HashData(bytes)));
                return utf8.GetString(bytes).ReplaceLineEndings("\n");
            }

            var profile = new TranslationProfile(Read);
            var pages = selected.Select(path => new TranslationPage(path, Read(path), destinations, profile)).ToArray();
            var fingerprint = Convert.ToHexString(SHA256.HashData(
                JsonSerializer.SerializeToUtf8Bytes(new { Format, inputs, destinations, pages })));

            if (phase is "review" or "render")
                await ReadPreviousAsync(pages, fingerprint, phase == "review" ? "draft" : "review");
            if (phase == "render")
            {
                var directory = Stage(cwd, args[1], pages);
                return new([], Translation: Result.Element(new { phase, fingerprint, directory, files = selected.Length }));
            }
            if (phase != "plan")
                await InferAsync(phase, args[1], profile, pages);

            return new([], Translation: Result.Element(new { phase, fingerprint, pages }));
        }
        catch (Exception ex) when (ex is InvalidDataException or ArgumentException or KeyNotFoundException
            or JsonException or InvalidOperationException or RegexMatchTimeoutException or FormatException)
        {
            return Result.Error(new("invalid-translation", ex.Message));
        }
        catch (Exception ex) when (Paths.IsAccessError(ex) || ex is HttpRequestException or TaskCanceledException
            or SocketException or NotSupportedException)
        {
            return Result.Error(new("translation-unavailable", ex.Message));
        }
    }

    // Regenerate all positions and paths locally. Only the text of matching units crosses stages.
    private static async Task ReadPreviousAsync(TranslationPage[] pages, string fingerprint, string expected)
    {
        var result = await JsonSerializer.DeserializeAsync<JsonElement>(Console.OpenStandardInput());
        var batch = result.GetProperty("translation");
        var received = batch.GetProperty("pages");
        if (result.GetProperty("status").GetString() != "ok" || batch.GetProperty("phase").GetString() != expected
            || batch.GetProperty("fingerprint").GetString() != fingerprint || received.GetArrayLength() != pages.Length)
            throw new InvalidDataException($"Expected a complete {expected} for the same inputs.");
        for (int i = 0; i < pages.Length; ++i)
        {
            var page = pages[i];
            var units = received[i].GetProperty("units");
            if (received[i].GetProperty("source").GetString() != page.Source
                || received[i].GetProperty("target").GetString() != page.Target || units.GetArrayLength() != page.Units.Count)
                throw new InvalidDataException($"Mismatched page: {page.Source}");
            for (int j = 0; j < page.Units.Count; ++j)
            {
                var unit = page.Units[j];
                var supplied = units[j];
                var value = supplied.GetProperty("text").GetString();
                if (supplied.GetProperty("english").GetString() != unit.English
                    || supplied.GetProperty("section").GetString() != unit.Section || string.IsNullOrWhiteSpace(value))
                    throw new InvalidDataException($"{page.Source}, unit {j + 1}: incomplete or stale text.");
                unit.Text = value;
            }
        }
    }

    private static string Stage(string root, string destination, TranslationPage[] pages)
    {
        var directory = Path.GetFullPath(destination);
        if (directory == root || directory.StartsWith(root + Path.DirectorySeparatorChar, StringComparison.Ordinal)
            || Path.Exists(directory))
            throw new InvalidDataException("Choose a new output directory outside the checkout.");
        for (var parent = Directory.GetParent(directory); parent != null; parent = parent.Parent)
        {
            if (parent.LinkTarget != null)
                throw new InvalidDataException($"Output path passes through a symbolic link: {parent.FullName}");
        }
        var output = pages.Select(p => (p.Target, Body: p.Render())).ToArray();
        foreach (var page in output)
        {
            var file = Path.Combine(directory, page.Target);
            Directory.CreateDirectory(Path.GetDirectoryName(file)!);
            using var writer = new StreamWriter(File.Open(file, FileMode.CreateNew, FileAccess.Write));
            writer.Write(page.Body);
        }
        return directory;
    }

    private static async Task InferAsync(string phase, string path, TranslationProfile profile, TranslationPage[] pages)
    {
        var endpoint = new UnixDomainSocketEndPoint(path);
        using var http = new HttpClient(new SocketsHttpHandler
        {
            AllowAutoRedirect = false,
            UseProxy = false,
            ConnectCallback = async (_, token) =>
            {
                var socket = new Socket(AddressFamily.Unix, SocketType.Stream, ProtocolType.Unspecified);
                try
                {
                    await socket.ConnectAsync(endpoint, token);
                    return new NetworkStream(socket, ownsSocket: true);
                }
                catch
                {
                    socket.Dispose();
                    throw;
                }
            },
        }) { Timeout = TimeSpan.FromMinutes(5) };
        var draft = phase == "draft";
        await Parallel.ForEachAsync(pages.SelectMany(page => page.Units),
            new ParallelOptions { MaxDegreeOfParallelism = draft ? 16 : 12 }, async (unit, token) =>
            {
                var prior = unit.Text is { } text && TranslationPage.Preserved(unit, text) ? text : null;
                var request = new
                {
                    model = draft ? "hy-mt" : "editor",
                    messages = new[] { new { role = "user", content = profile.Prompt(phase, unit, prior) } },
                    temperature = draft ? 0.13 : 0.10, top_k = 20, top_p = draft ? 0.6 : 0.9,
                    repeat_penalty = draft ? 1.04 : 1.02, seed = draft ? 42 : 112,
                    max_tokens = Math.Clamp(unit.English.Length + 160, 256, 3072),
                    chat_template_kwargs = new { enable_thinking = false },
                };
                using var body = new StringContent(JsonSerializer.Serialize(request), Encoding.UTF8, "application/json");
                using var response = await http.PostAsync("http://localhost/v1/chat/completions", body, token);
                response.EnsureSuccessStatusCode();
                var reply = await response.Content.ReadFromJsonAsync<JsonElement>(token);
                var choices = reply.GetProperty("choices");
                if (choices.GetArrayLength() != 1 || choices[0].GetProperty("finish_reason").GetString() != "stop"
                    || choices[0].GetProperty("message").GetProperty("content").GetString()?.Trim() is not { Length: > 0 } answer)
                    throw new InvalidDataException($"Missing or truncated {phase} reply for {unit.Section}.");
                unit.Text = answer;
            });
    }
}
