using Microsoft.VisualStudio.TestTools.UnitTesting;

namespace Eng.Tests;

[TestClass]
public class InventoryTests
{
    private const string Target = "Orders/Client/package.json";
    private const string Gone = "Orders/Gone.csproj";

    // CheckInventory.tla. A separate absent project makes the difference
    // between unobserved paths and unreadable contents visible in the result.
    [TestMethod]
    public async Task CheckInventory()
    {
        var cases =
            from source in new[] { "tracked", "added", "ignored" }
            from state in new[] { "project", "outside", "unresolved", "absent", "unseen" }
            from registered in new[] { true, false }
            from covered in new[] { true, false }
            select (source, state, registered, covered);

        var count = 0;
        foreach (var (source, state, registered, covered) in cases)
        {
            var ws = new Workspace();
            ws.Catalog.Components["Orders"] = new("Orders.csproj",
                registered ? ["Gone.csproj", "Client/package.json"] : ["Gone.csproj"], []);
            ws.Add("Orders/Orders.csproj", "<Project />");
            ws.MakeDirectory("Orders/Client");
            if (state != "absent")
            {
                ws.Add(Target, state == "outside" ? """{"type":"module"}""" : """{"name":"Client"}""");
            }

            if (state == "unseen")
            {
                ws.Denied.Add("Orders/Client");
            }
            else if (state == "unresolved")
            {
                ws.UnreadableFiles.Add(Target);
            }

            // Git combines tracked and non-ignored local names into one list.
            ws.Listing = Workspace.Output(source == "ignored" ? "" : Target + "\0", covered ? 0 : 1);
            var result = await ws.Run(null);
            var scenario = $"{source} {state} registered={registered} covered={covered}";
            var inScope = source != "ignored" || registered;
            var complete = covered && (!inScope || state != "unseen");
            bool Has(string code, string path) => result.Diagnostics.Any(d => d.Code == code && d.Path == path);
            Assert.AreEqual(complete, Has("missing-path", Gone), scenario);
            Assert.AreEqual(complete && registered && state == "absent", Has("missing-path", Target), scenario);
            Assert.AreEqual(inScope && !registered && state == "project", Has("unregistered-project", Target), scenario);
            Assert.AreEqual(registered && state == "outside", Has("registration-conflict", Target), scenario);
            Assert.AreEqual(inScope && state == "unresolved", Has("read-failed", Target), scenario);
            Assert.AreEqual(!complete, result.Diagnostics.Any(d => d.Code == "incomplete-scan"), scenario);
            Assert.AreEqual(!complete || (inScope && state == "unresolved") ? "incomplete" : "failed",
                result.Status, scenario);
            count++;
        }

        Assert.AreEqual(60, count);
    }

    [TestMethod]
    public async Task EachMissingRegistrationIdentifiesItsFirstMissingSegment()
    {
        var ws = new Workspace();
        ws.Catalog.Components["Orders"] = new("Orders.csproj", ["lib/One.csproj", "lib/Two.csproj"], []);
        ws.Add("Orders/Orders.csproj", "<Project />");
        var result = await ws.Run(null);
        Assert.AreEqual("failed", result.Status);
        CollectionAssert.AreEquivalent(new[] { "Orders/lib/One.csproj", "Orders/lib/Two.csproj" },
            result.Diagnostics.Select(d => d.Path).ToArray());
        foreach (var issue in result.Diagnostics)
        {
            Assert.AreEqual("missing-path", issue.Code);
            Assert.AreEqual("Orders/lib", issue.RelatedPaths?.Single());
        }
    }
}
