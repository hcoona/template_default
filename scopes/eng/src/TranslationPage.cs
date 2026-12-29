using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using Markdig;
using Markdig.Extensions.AutoIdentifiers;
using Markdig.Renderers.Html;
using Markdig.Syntax;
using Markdig.Syntax.Inlines;

namespace Eng;

internal sealed record TranslationUnit(string Section, string English, string[] Terms)
{
    public string? Text { get; set; }
}

// Only inline content is sent for translation. The original Markdown owns block
// delimiters, link destinations, code blocks, attribution and source anchors.
internal sealed class TranslationPage
{
    private static readonly MarkdownPipeline Pipeline = new MarkdownPipelineBuilder()
        .UsePipeTables().UsePreciseSourceLocation().UseAutoIdentifiers(AutoIdentifierOptions.GitHub).Build();
    private static readonly Regex Id = new(@"(?<![A-Za-z0-9_])[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-\d+(?![A-Za-z0-9_])");
    private static readonly Regex Protected = new(@"`[^`]+`|\]\(\d+\)|\*\*|" + Id);
    private const string Guide = "repo/docs/01-governance/zh-Hans/";
    private readonly string original;
    private readonly List<(int Start, int Length, string[] Links)> spans = [];

    public string Source { get; }
    public string Target { get; }
    public List<TranslationUnit> Units { get; } = [];

    public static string? Destination(string path)
    {
        if (path == "README.md") return Guide + "overview.md";
        if (path.Contains("/zh-Hans/")) return null;
        var match = Regex.Match(path, @"^(repo|scopes/.+?)/(docs|tests|verification)/(.+)$");
        if (!match.Success) return null;
        var owner = match.Groups[1].Value + "/docs/";
        var kind = match.Groups[2].Value;
        var rest = match.Groups[3].Value;
        if (kind == "docs" && rest.StartsWith("00-human-input/", StringComparison.Ordinal)
            && (path.EndsWith(".md") || path.EndsWith("-workflow.json")))
            return owner + "01-governance/zh-Hans/sources/" + Path.ChangeExtension(rest["00-human-input/".Length..], ".md");
        if (!path.EndsWith(".md")) return null;
        if (kind != "docs") return owner + "06-acceptance/zh-Hans/" + kind + "/" + rest;
        if (rest == "README.md") return owner + "01-governance/zh-Hans/README.md";
        return owner + rest.Insert(rest.IndexOf('/') + 1, "zh-Hans/");
    }

    private static string Conversation(string json)
    {
        var log = JsonSerializer.Deserialize<JsonElement>(json);
        var text = new StringBuilder($"# {log.GetProperty("title")}\n\n[原始会话]({log.GetProperty("source_url")})\n");
        var number = 0;
        foreach (var message in log.GetProperty("messages").EnumerateArray())
        {
            string Field(string key) => message.GetProperty(key).GetString() ?? "";
            var role = Field("role");
            var channel = Field("channel");
            var speaker = role switch { "assistant" => "助手", "user" => "用户", _ => role };
            var label = channel switch { "commentary" => "进度说明", "final" => "最终回答", "" => "提问", _ => channel };
            text.Append($"\n## {++number} · {speaker} · {label}\n\n`{Field("id")}` · `{role}`");
            if (channel != "") text.Append($" · `{channel}`");
            var body = Field("text").Trim();
            var nested = new StringBuilder(body);
            foreach (var h in Markdown.Parse(body, Pipeline).Descendants<HeadingBlock>().Reverse())
                if (h.Level < 5) nested.Insert(h.Span.Start, "##");
            text.Append($"\n\n{nested}\n");
        }
        return text.ToString();
    }

    public TranslationPage(string source, string input, Dictionary<string, string> paths, TranslationProfile profile)
    {
        Source = source;
        Target = paths[source];
        var body = source.EndsWith(".json") ? Conversation(input)
            : Regex.Replace(input, @"\A(# [^\n]+\n\n)\[简体中文\]\(.*\n\n?", "$1");
        original = Localize(body, paths);
        string section = "";
        foreach (var leaf in Markdown.Parse(original, Pipeline).Descendants<LeafBlock>())
        {
            if (leaf.Inline?.FirstChild is not { } first || leaf.Inline.LastChild is not { } last) continue;
            int start = first.Span.Start, end = last.Span.End + 1;
            if (start < 0 || end <= start || end > original.Length ||
                spans.Count > 0 && start < spans[^1].Start + spans[^1].Length)
                throw new InvalidDataException($"{source}:{leaf.Line + 1}: invalid Markdown span.");
            // Pipe-table padding belongs to the document, not to the translated cell.
            while (start < end && char.IsWhiteSpace(original[start])) start++;
            while (end > start && char.IsWhiteSpace(original[end - 1])) end--;
            var raw = original[start..end];
            var urls = new List<string>();
            var english = Regex.Replace(raw, @"`[^`]+`|\]\(([^()\s]+)\)", m =>
            {
                if (!m.Groups[1].Success) return m.Value;
                urls.Add(m.Groups[1].Value);
                return $"]({urls.Count})";
            });
            english = Regex.Replace(english, @"[ \t]*\n\s*", " ");
            if (leaf is HeadingBlock) section = english;
            var prose = Protected.Replace(english, "");
            if (!Regex.IsMatch(prose, "[a-zA-Z]") || Regex.IsMatch(prose, @"^[A-Z0-9 /+#.-]+$")
                || Regex.IsMatch(english, @"^\\\[.*\\\]$") || english is "template_default" or "eng")
                continue;

            spans.Add((start, end - start, urls.ToArray()));
            Units.Add(new(section, english, profile.Hints(section, english)));
        }
    }

    private string Relative(string path) =>
        Path.GetRelativePath(Path.GetDirectoryName(Target)!, path).Replace('\\', '/');

    private string Localize(string body, Dictionary<string, string> paths)
    {
        var buffer = new StringBuilder(body);
        var links = Markdown.Parse(body, Pipeline).Descendants<LinkInline>().OrderByDescending(l => l.UrlSpan.Start);
        foreach (var link in links)
        {
            if (link.Url is not { Length: > 0 } url || url[0] is '#' or '/' || Uri.IsWellFormedUriString(url, UriKind.Absolute))
                continue;
            var span = link.UrlSpan;
            if (span.Start < 0 || span.End >= body.Length || body[span.Start..(span.End + 1)] != url)
                throw new InvalidDataException($"{Source}: unsupported link syntax for {url}");
            var parts = url.Split('#', 2);
            var file = Path.GetRelativePath(".", Path.Combine(Path.GetDirectoryName(Source)!, parts[0])).Replace('\\', '/');
            var target = Relative(paths.GetValueOrDefault(file, file));
            if (url.EndsWith('/') && !target.EndsWith('/')) target += "/";
            if (parts.Length == 2) target += "#" + parts[1];
            buffer.Remove(span.Start, span.Length).Insert(span.Start, target);
        }
        return buffer.ToString();
    }

    public static bool Preserved(TranslationUnit unit, string translation)
    {
        static IEnumerable<string> Markers(string s) => Protected.Matches(s).Select(m => m.Value).Order(StringComparer.Ordinal);
        return !string.IsNullOrWhiteSpace(translation) && !translation.AsSpan().ContainsAny('\n', '\r')
            && Markers(unit.English).SequenceEqual(Markers(translation));
    }

    // Compare parser observations before inserting the standard navigation.
    private static IEnumerable<string> Shape(MarkdownDocument doc)
    {
        foreach (var block in doc.Descendants<Block>())
        {
            yield return block switch
            {
                HeadingBlock h => $"heading {h.Level}",
                ListBlock l => $"list {l.IsOrdered}",
                CodeBlock b => $"code {b.Lines}",
                HtmlBlock b => $"html {b.Lines}",
                _ => block.GetType().Name,
            };
            // Word order may move links within a paragraph, never between cells or paragraphs.
            if (block is not LeafBlock { Inline: { } inline }) continue;
            var markers = inline.Descendants().Select(node => node switch
            {
                LinkInline l => $"link {l.IsImage} {l.Url}",
                CodeInline c => $"inline {c.Content}",
                HtmlInline h => $"html {h.Tag}",
                EmphasisInline e => $"emphasis {e.DelimiterCount}",
                _ => null,
            });
            foreach (var marker in markers.OfType<string>().Order(StringComparer.Ordinal)) yield return marker;
        }
    }

    public string Render()
    {
        var output = new StringBuilder(original);
        for (var i = Units.Count - 1; i >= 0; --i)
        {
            var (start, length, urls) = spans[i];
            var unit = Units[i];
            if (unit.Text is not { } value || !Preserved(unit, value))
                throw new InvalidDataException($"{Source}, unit {i + 1}: missing text or changed protected content.");
            var expanded = Regex.Replace(value, @"`[^`]+`|\]\((\d+)\)", m =>
                m.Groups[1].Success ? $"]({urls[int.Parse(m.Groups[1].Value) - 1]})" : m.Value);
            output.Remove(start, length).Insert(start, expanded);
        }

        var before = Markdown.Parse(original, Pipeline);
        var after = Markdown.Parse(output.ToString(), Pipeline);
        if (!Shape(before).SequenceEqual(Shape(after)))
            throw new InvalidDataException($"{Source}: changed Markdown structure, code or links.");
        var headings = before.Descendants<HeadingBlock>().Zip(after.Descendants<HeadingBlock>()).ToArray();
        if (headings.Length == 0 || headings[0].First.Level != 1)
            throw new InvalidDataException($"{Source}: missing document title.");
        var note = Source.Contains("/00-human-input/") ? "原始资料的简体中文译本，请以原文及原作者的表述为准。" : "简体中文机器译本，请以原文为准。";
        var bar = $"\n\n> [中文目录]({Relative(Guide + "index.md")}) · [原文]({Relative(Source)}) · [术语表]({Relative(Guide + "glossary.md")}) · {note}";
        foreach (var (old, current) in headings.Reverse())
        {
            if (old == headings[0].First) output.Insert(current.Span.End + 1, bar);
            var anchor = old.GetAttributes().Id;
            if (!string.IsNullOrEmpty(anchor) && anchor != current.GetAttributes().Id)
                output.Insert(current.Span.Start, $"<a name=\"{anchor}\"></a>\n\n");
        }
        return output.ToString();
    }
}
