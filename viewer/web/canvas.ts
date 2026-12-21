import { select } from "d3-selection";
import { zoom, zoomIdentity } from "d3-zoom";
import "d3-transition";
import { render } from "./diagram.js";
import type { Concept, Snapshot, View } from "./model";

// Angular owns the controls. D3 owns the contents of the diagram SVG.
export function canvas(
  map: SVGSVGElement,
  onSelect: (item: Concept | null) => void,
  onZoom: (k: number) => void,
) {
  const svg = select(map);
  let diagram: ReturnType<typeof render> | undefined;
  const zoomer = zoom<SVGSVGElement, unknown>()
    .scaleExtent([0.01, 6])
    .extent((): [[number, number], [number, number]] => [
      [0, 0],
      [map.clientWidth, map.clientHeight],
    ])
    .on("zoom", (event) => {
      diagram?.stage.attr("transform", event.transform);
      onZoom(Math.round(event.transform.k * 100));
    });
  svg
    .call(zoomer)
    .on("dblclick.zoom", null)
    .on("click", () => onSelect(null));
  function fit(scale?: number) {
    if (!diagram) return;
    const [x, y, w, h] = diagram.box;
    const width = map.clientWidth,
      height = map.clientHeight;
    const k =
      scale ??
      Math.max(0.01, Math.min((width - 64) / w, (height - 112) / h, 1.3));
    svg.call(
      zoomer.transform,
      zoomIdentity
        .translate(
          width / 2 - (x + w / 2) * k,
          (height - 46) / 2 - (y + h / 2) * k,
        )
        .scale(k),
    );
  }
  const observer = new ResizeObserver(() => fit());
  observer.observe(map);
  return {
    fit,
    scale: (k: number) => svg.call(zoomer.scaleBy, k),
    destroy() {
      observer.disconnect();
      svg.on(".zoom", null).on("click", null);
    },
    draw(
      data: Snapshot["data"],
      view: View,
      automatic: boolean,
      labels: boolean,
    ) {
      diagram = render(svg, data, view, {
        automatic,
        labels,
        onSelect: (item: Concept | null = null) => onSelect(item),
      });
      fit();
    },
    highlight(item: Concept | null) {
      svg
        .selectAll<SVGGElement, unknown>(".item")
        .classed("selected", function () {
          return this.dataset.id === item?.id;
        });
    },
    download(filename: string) {
      if (!diagram) return;
      const [x, y, w, h] = diagram.box;
      const clone = map.cloneNode(true) as SVGSVGElement;
      clone.removeAttribute("id");
      clone.setAttribute("viewBox", [x - 28, y - 28, w + 56, h + 56].join(" "));
      clone.setAttribute("width", String(w + 56));
      clone.setAttribute("height", String(h + 56));
      clone.removeAttribute("style");
      clone.querySelector(".stage")?.removeAttribute("transform");
      clone.querySelectorAll(".item").forEach((e) => {
        e.removeAttribute("tabindex");
        e.removeAttribute("role");
      });
      const a = document.createElement("a");
      a.download = filename;
      a.href = URL.createObjectURL(
        new Blob([new XMLSerializer().serializeToString(clone)], {
          type: "image/svg+xml",
        }),
      );
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    },
  };
}
