"use strict";

// Isolate each SVG as an image. The source stays available if rendering fails.
async function renderDiagrams() {
  mermaid.initialize({
    startOnLoad: false,
    securityLevel: "strict",
    suppressErrorRendering: true,
    theme: "base",
    themeVariables: {
      primaryColor: "#edf3ff",
      primaryTextColor: "#14213c",
      primaryBorderColor: "#5280e8",
      lineColor: "#46618c",
      fontFamily: "Arial, Microsoft YaHei, sans-serif"
    }
  });

  for (const [index, figure] of document.querySelectorAll("[data-mermaid]").entries()) {
    const source = figure.querySelector("[data-mermaid-source]").textContent;
    const button = figure.querySelector("button");
    const image = figure.querySelector("img");
    try {
      const { svg } = await mermaid.render("diagram-" + index, source);
      const diagram = new DOMParser().parseFromString(svg, "image/svg+xml").documentElement;
      const width = diagram.viewBox.baseVal.width;
      button.style.setProperty("--diagram-width", width + "px");
      button.title = button.getAttribute("aria-label");
      image.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg);
      await image.decode();
      button.onclick = () => {
        const expanded = button.getAttribute("aria-pressed") === "true";
        button.setAttribute("aria-pressed", String(!expanded));
        if (expanded) figure.scrollIntoView({ block: "nearest" });
      };
      figure.querySelector(".diagram-pan").hidden = false;
      figure.querySelector("details").open = false;
    } catch (error) {
      console.error("Could not render diagram", index + 1, error);
    }
  }
}

renderDiagrams();
