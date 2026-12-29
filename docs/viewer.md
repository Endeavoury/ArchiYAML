# ArchiYAML viewer

Explore a diagram, search for a service and follow its relationships across views. You can also share a selection or export a diagram.

Run the following command at the repository root with Docker Compose installed.

```sh
docker compose up --build -d --wait
```

Open [http://127.0.0.1:8080](http://127.0.0.1:8080). The web service serves static files and forwards `/api` to the [standalone JSON API](api.md). Compose mounts the [Google example](../example/google/README.md) read-only by default. To load your own projects, use **Open YAML** or set `ARCHIYAML_MODELS=./models` before starting Compose. To switch between Google and US Intelligence, [start both examples](../README.md#explore-both-examples).

## Open your project

**Open YAML** accepts a self-contained model file or a folder. For a multi-file project, select the folder containing the project YAML and its element directory. Choose the top-level project if several files appear. The viewer sends YAML files at the root and one level below to its server, up to 1,000 files and 8 MiB per JSON request. Select a dedicated folder without secrets. The server processes the files in memory for that request. Reopen the folder to read edits.

For regular use, mount a dedicated project directory instead. The directory must be readable by the non-root container user. Use the reload button next to the project name to see saved changes.

```sh
ARCHIYAML_MODELS="$HOME/my-architecture" ARCHIYAML_PORT=8080 docker compose up -d --wait
docker compose logs web api
docker compose down
```

## Explore a running project

Select a record and expand **Impact analysis** to follow a path or open **Quality** for project-wide findings. The API reads the latest saved data. Reload the diagram if a model has changed. See [exports and policy checks](governance.md) and [optional collaboration and chat](workspace.md). Static demos and uploaded snapshots use local navigation and exports only.

## Independent images

Both Compose builds use the repository root as their context, with separate Dockerfiles. Only the API mounts the model directory at runtime. Start either the API alone or both services.

```sh
docker compose up -d --build --wait api
curl -fsS http://127.0.0.1:8000/api/projects
docker compose up -d --build --wait web
```

For deployment without Compose, these commands use a private Docker network and an explicit model mount.

```sh
docker build -f src/backend/api/Dockerfile -t archiyaml-api:local .
docker build -f src/frontend/Dockerfile -t archiyaml-web:local .
docker network create archiyaml
docker run -d --name api --network archiyaml -v "$PWD/models:/models:ro" -p 127.0.0.1:8000:8000 archiyaml-api:local
docker run -d --name web --network archiyaml -p 127.0.0.1:8080:8080 archiyaml-web:local
```

Set `ARCHIYAML_PORT` and `ARCHIYAML_API_PORT` to change the host ports in Compose. For a separately hosted API, set `API_UPSTREAM` in the web container to a reachable backend address such as `api.internal:8000`. The default is `api:8000`.

Readers need no credentials. The optional SQLite workspace requires a token for edits and activity history. Keep the port local. Every visitor can read the models in the mounted directory. The viewer bundles scripts, icons and the Inter font locally and requires no CDN.

## Explore the diagram

- Select a view in the sidebar. A model without views gets an automatic overview of all elements and relationships.
- Search names, IDs, groups and types with `/`. Select an item to inspect its type definition, properties and metadata. When it belongs to another view, the inspector links to that view.
- Drag the canvas to pan. Use the wheel or zoom controls to change scale and **Fit diagram** to recenter. **Auto layout** temporarily ignores saved bounds and bendpoints.
- **Labels** toggles automatic relationship type captions. Explicit names, flow labels and influence strengths remain visible when space allows. **Legend** lists colors and relationship notation.
- Select the validation status for diagnostics. The server validates the complete model. Unknown relationship triples are marked unchecked according to the [coverage policy](sources.md).
- Open **Export** and choose **SVG**, **PNG** or **PDF** to download the entire current diagram, including off-screen content. Press Escape to close the list. The viewer never edits source YAML.

## Share a diagram or selection

Use **Copy view link** in the toolbar for the diagram alone. Select a box or line, then use **Copy element link** or **Copy relationship link** in the details panel. The browser address also follows the current selection.

On [archiyaml.com](https://archiyaml.com/demos/), each diagram has its own path, such as [the Google overview](https://archiyaml.com/google/view/overview/). Select an element or relationship and copy its link to share that selection in the same diagram. Older links still open.

For a mounted `orders.yaml` the URL ends in `?project=orders.yaml#view/overview`, `?project=orders.yaml#element/tracking?view=overview` or `?project=orders.yaml#relationship/supports?view=overview`. Static sites omit the project query parameter.

Links use IDs and survive display renames. Without a matching view hint the viewer opens the first view containing the item. Existing links such as `#overview` still work. Docker links also include the mounted project filename. Recipients need access to the same server and project. Temporary uploads have no persistent URL, so the copy buttons stay hidden.

## Architecture levels

Set `metadata.labels.architecture` on a view to `enterprise`, `domain`, `solution` or `system`. The sidebar groups labeled views in declaration order. Search a level name to display its views. Unlabeled views remain available individually. The label organizes views independently of ArchiMate groups and the optional viewpoint. The REST and MCP view lists expose this label as `architecture`.

## Styling

The Angular 22 viewer uses [spartan-ng Brain](https://www.spartan.ng/) for buttons, search input, collapsible navigation and layout and label toggles. The [template](../src/frontend/web/viewer.html) and [stylesheet](../src/frontend/web/app.css) control their appearance. The [canvas adapter](../src/frontend/web/canvas.ts) connects Angular selection and zoom controls to the diagram.

The SVG renderer uses D3 for drawing and interactions, Dagre for directed layout, and hand-authored vector symbols based on the N221 cards. Colors are a display palette. Physical assets share Technology green. All 11 relationship types have marker and line conventions. Access arrows follow the access mode. An Association to another relationship attaches at its midpoint.

Use three- or six-digit hexadecimal colors. Set defaults in the view's `style.node` and `style.edge`. Individual node and edge styles take precedence. Example view specification for [orders.yaml](../tests/fixtures/orders.yaml) follows.

```yaml
direction: BT
style:
  node: {color: '#18293a'}
  edge: {stroke: '#435169'}
nodes:
  - file: fulfill.yaml
    bounds: {x: 40, y: 30, width: 218, height: 88}
    style: {fill: '#fff1ae', stroke: '#c59222'}
  - file: tracking.yaml
    bounds: {x: 40, y: 230, width: 218, height: 88}
edges:
  - ref: supports
    style: {stroke: '#005a76'}
    bendpoints: [{x: 149, y: 174}]
```

Bounds use top-left coordinates in SVG units. Missing positions use Dagre layout. Dense diagrams can have crossings or overlapping labels. Use separate views or explicit routes for precise placement. Cyclic edge-to-edge attachments cannot be drawn.

## Development

The [HTTP adapter](../src/backend/api/server.py) uses the ArchiYAML Python library. The [renderer](../src/frontend/web/diagram.js) consumes normalized model data and the selected view. The optional local workflow uses Python 3.11+ and Node 22.22.3+, 24.15.0+ or 26+.

```sh
python -m pip install -e '.[test,api]'
python -m pytest -q
npm ci --prefix src/frontend
npm test --prefix src/frontend
npm run build --prefix src/frontend
npm run preview --prefix src/frontend -- "$PWD/tests/fixtures/orders.yaml" overview "$PWD/src/frontend/dist/overview.svg"
ARCHIYAML_MODELS="$PWD/tests/fixtures" python -m uvicorn --app-dir src/backend api.asgi:app --port 8000
```

`npm test` compiles the Angular app and runs the Node and jsdom tests in `src/frontend/test/*.test.js`. The Docker image serves the production build from `src/frontend/dist/build/browser/`.

The development API serves REST and [MCP](mcp.md). Use Compose to run the website. The preview command writes the selected diagram to SVG using the same renderer as the website.


## GitHub Pages

The [release workflow](releases.md#publish-the-pages-demos) updates the product homepage and both public demos on each stable release. The following commands build a standalone local preview.

Hosting the interactive viewer for third parties requires [prior written permission](../LICENSE.md). You may share your own exported diagrams and model data.

The [homepage](https://archiyaml.com/) follows an order through seven layers. Scroll or choose a layer, then select **Inspect the YAML** to compare both elements with the relationship and view in the [delivery manifest](demo/delivery/architecture.yaml).

The [documentation viewer](https://archiyaml.com/documentation/) opens the first-model guide. The sidebar shows the parent page, the current topic and its other articles. Search by topic, title or file path to open any tracked Markdown file. On small screens, select **Browse documentation**. Each article has a shareable URL and a **View on GitHub** link.

Choose [View demos](https://archiyaml.com/demos/) or scroll past the seven layers to open Google at `google/` or US Intelligence at `intelligence/`. Old Google diagram bookmarks at the site root still work. Select the project name in the header to switch to **US Intelligence** or back to **Google**. To build just one project without the selector, append `-- "$PWD/example/intelligence/intelligence.yaml"` to the build command. Use an absolute path because npm runs the script inside `src/frontend/`. Optionally append a public HTTPS URL to show a **View YAML** button.

```sh
python -m pip install -e .
npm ci --prefix src/frontend
npm run pages --prefix src/frontend
python -m http.server 8081 --bind 127.0.0.1 --directory src/frontend/dist/pages
```

The full build requires a Git checkout. Open the [local homepage](http://127.0.0.1:8081/), check the example links and try searching for a kind in **Documentation**.

Review the complete model, including its properties, before publishing `src/frontend/dist/pages`. The build validates the selected project strictly and includes its JSON export and kind definitions. Only the API deployment provides REST, MCP and uploads.

## Interactive diagrams

Open **Diagram tools** to switch theme, show the minimap or present the current view full screen. Click a rectangle on the minimap to center that node. Select a record to highlight its links. Right-click a node or relationship for a link or to fit the view.

Choose **Move nodes** to drag a node and reroute its relationships. Static demos and local projects keep layout changes in the current browser session. Export the diagram before reloading. In an editable shared workspace, supply the edit token in the inspector first. Each drop saves a revision.

For a comparison, export a baseline with `archiyaml export > before.json`, then open the updated model and choose **Compare with JSON**. The comparison lists added, removed and changed records by ID. Green and amber outlines indicate additions and changes visible on the current diagram. Clear the comparison from Diagram tools.

Generate a Mermaid flowchart from the CLI. Select a view ID, layer or focus object. The default focus depth is one hop. For machine-readable output, use `--format json`.

```sh
archiyaml diagram --viewpoint overview --direction LR --format mermaid
archiyaml diagram --layer application
archiyaml diagram --focus tracking --depth 2
```
