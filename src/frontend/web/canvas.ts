import { PDFDocument } from "pdf-lib";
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
  viewport: (bounds: number[]) => void,
  moving: () => boolean,
) {
  const svg = select(map);
  let diagram: ReturnType<typeof render> | undefined;
  const zoomer = zoom<SVGSVGElement, unknown>()
    .filter((e) => !moving() && (!e.ctrlKey || e.type === "wheel") && !e.button)
    .scaleExtent([0.01, 6])
    .extent((): [[number, number], [number, number]] => [
      [0, 0],
      [map.clientWidth, map.clientHeight],
    ])
    .on("zoom", (event) => {
      diagram?.stage.attr("transform", event.transform);
      onZoom(Math.round(event.transform.k * 100));
      const { x, y, k } = event.transform;
      viewport([-x / k, -y / k, map.clientWidth / k, map.clientHeight / k]);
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
    box: () => diagram?.box ?? [0, 0, 1, 1],
    center: (x: number, y: number) => svg.call(zoomer.translateTo, x, y),
    positions: () => structuredClone(diagram?.positions ?? {}),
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
    mark(rows: { id: string; change: string }[]) {
      const changes = new Map(rows.map((r) => [r.id, r.change]));
      svg
        .selectAll<SVGGElement, unknown>(".item")
        .attr("data-change", function () {
          return changes.get(this.dataset.id!) ?? null;
        });
    },
    highlight(item: Concept | null, edges: Concept[]) {
      const adjacent = new Set<string>();
      if (item)
        for (const edge of edges)
          if ([edge.id, edge.source, edge.target].includes(item.id)) {
            adjacent.add(edge.id);
            adjacent.add(edge.source!);
            adjacent.add(edge.target!);
          }
      svg
        .selectAll<SVGGElement, unknown>(".item")
        .classed("related", function () {
          return adjacent.has(this.dataset.id!);
        });
      svg
        .selectAll<SVGGElement, unknown>(".item")
        .classed("selected", function () {
          return this.dataset.id === item?.id;
        });
    },
    async download(filename: string) {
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
      let file = new Blob([new XMLSerializer().serializeToString(clone)], {
        type: "image/svg+xml",
      });
      if (!filename.endsWith(".svg")) {
        const image = new Image();
        const url = URL.createObjectURL(file);
        try {
          image.src = url;
          await image.decode();
          const canvas = document.createElement("canvas");
          const scale = Math.min(
            2,
            8192 / (w + 56),
            8192 / (h + 56),
            Math.sqrt(24000000 / ((w + 56) * (h + 56))),
          );
          canvas.width = Math.ceil((w + 56) * scale);
          canvas.height = Math.ceil((h + 56) * scale);
          const context = canvas.getContext("2d")!;
          context.fillStyle = "white";
          context.fillRect(0, 0, canvas.width, canvas.height);
          context.drawImage(image, 0, 0, canvas.width, canvas.height);
          file = await new Promise<Blob>((resolve, reject) =>
            canvas.toBlob((b) =>
              b ? resolve(b) : reject(Error("Image is too large")),
            ),
          );
          if (filename.endsWith(".pdf")) {
            const pdf = await PDFDocument.create();
            const bitmap = await pdf.embedPng(
              new Uint8Array(await file.arrayBuffer()),
            );
            const page = pdf.addPage([canvas.width, canvas.height]);
            page.drawImage(bitmap, {
              x: 0,
              y: 0,
              width: canvas.width,
              height: canvas.height,
            });
            file = new Blob([new Uint8Array(await pdf.save())], {
              type: "application/pdf",
            });
          }
        } finally {
          URL.revokeObjectURL(url);
        }
      }
      const a = document.createElement("a");
      a.download = filename;
      a.href = URL.createObjectURL(file);
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    },
  };
}
