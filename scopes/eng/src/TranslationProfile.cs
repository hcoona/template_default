using System.Text.Json;
using System.Text.RegularExpressions;

namespace Eng;

// Plain text data is shared by the local translator, the reviewer and offline plans.
internal sealed class TranslationProfile
{
    internal const string Directory = "repo/docs/07-operations/translation/";
    private readonly Dictionary<string, (string Kind, string English, string Chinese)> terms =
        new(StringComparer.OrdinalIgnoreCase);
    private readonly Dictionary<string, List<(Regex Context, string Chinese)>> senses =
        new(StringComparer.OrdinalIgnoreCase);
    private readonly Regex matcher;
    private readonly JsonElement instructions;

    public TranslationProfile(Func<string, string> read)
    {
        instructions = JsonSerializer.Deserialize<JsonElement>(read(Directory + "instructions.json"));
        foreach (var phase in new[] { "suggest", "draft", "review" })
        {
            if (string.IsNullOrWhiteSpace(instructions.GetProperty(phase).GetString()))
                throw new InvalidDataException($"Missing {phase} instruction.");
        }

        foreach (var (kind, english, chinese) in Rows(read(Directory + "terms.tsv"), "kind\tEnglish\tzh-Hans"))
        {
            if (kind is not ("term" or "phrase" or "modal" or "name" or "status")
                || !terms.TryAdd(english, (kind, english, chinese)))
                throw new InvalidDataException($"Invalid or duplicate glossary entry: {english}");
        }

        // Match whole phrases first. Plurals are aliases only when no exact entry exists.
        foreach (var term in terms.Values.ToArray())
        {
            if (term.Kind is "term" or "phrase")
            {
                string plural = term.English switch
                {
                    [.., 'y'] when term.English.Length > 1 && !"aeiou".Contains(term.English[^2]) => term.English[..^1] + "ies",
                    [.., 's' or 'x' or 'z'] or [.., 'c' or 's', 'h'] => term.English + "es",
                    _ => term.English + "s",
                };
                terms.TryAdd(plural, term);
            }
        }
        const RegexOptions flags = RegexOptions.IgnoreCase | RegexOptions.CultureInvariant;
        var alternatives = terms.Keys.OrderByDescending(x => x.Length).Select(Regex.Escape);
        matcher = new(@"(?<![a-z0-9_])(?:" + string.Join('|', alternatives) + @")(?![a-z0-9_])",
            flags, TimeSpan.FromSeconds(1));

        foreach (var (word, context, chinese) in Rows(read(Directory + "senses.tsv"), "English\tcontext\tzh-Hans"))
        {
            if (!terms.ContainsKey(word))
                throw new InvalidDataException($"Unknown term in senses.tsv: {word}");
            if (!senses.TryGetValue(word, out var rules))
                senses[word] = rules = [];
            rules.Add((new(context, flags, TimeSpan.FromMilliseconds(250)), chinese));
        }
    }

    private static IEnumerable<(string, string, string)> Rows(string text, string header)
    {
        var lines = text.TrimEnd('\n').Split('\n');
        if (lines.Length < 2 || lines[0] != header)
            throw new InvalidDataException($"Expected table with columns {header}.");
        foreach (var row in lines.Skip(1))
        {
            var fields = row.Split('\t');
            if (fields.Length != 3 || fields.Any(string.IsNullOrWhiteSpace))
                throw new InvalidDataException($"Invalid terminology row: {row}");
            yield return (fields[0], fields[1], fields[2]);
        }
    }

    public string[] Hints(string section, string english)
    {
        var text = Regex.Replace(english, @"`[^`]+`|\]\(\d+\)", " ");
        var result = new List<string>();
        foreach (Match hit in matcher.Matches(text))
        {
            var (kind, key, chinese) = terms[hit.Value];
            if (kind == "name" && key != hit.Value && !senses.ContainsKey(key)) continue;
            if (kind == "status" && text != key) continue;
            if (senses.TryGetValue(key, out var rules))
            {
                var marked = text.Insert(hit.Index + hit.Length, "⟧").Insert(hit.Index, "⟦");
                foreach (var (context, target) in rules)
                {
                    if (!context.IsMatch(marked + "\n" + section)) continue;
                    chinese = target;
                    break;
                }
            }
            if (chinese != "-") result.Add($"{hit.Value} 翻译成 {chinese}");
        }
        return result.Distinct().ToArray();
    }

    public string Prompt(string phase, TranslationUnit unit, string? draft)
    {
        string glossary = unit.Terms.Length == 0 ? "" : $"参考下面的翻译：\n{string.Join('\n', unit.Terms)}\n\n";
        var section = unit.Section.Length == 0 ? "" : $"工程文档章节：{unit.Section}\n";
        var body = phase == "review" ? $"英文：{unit.English}\n草稿：{draft}" : unit.English;
        return $"{section}{glossary}{instructions.GetProperty(phase).GetString()}\n\n{body}";
    }
}
