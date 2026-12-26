# ArchiYAML accessibility

You can explore a model through the viewer’s search results or read its elements and relationships as text. You do not need to follow lines across a diagram to find connected elements.

## Navigate the viewer with a keyboard

1. Press `/` to focus **Search model** when you are outside a form field or dialog.
2. Enter part of a name. Use `Tab` and `Shift+Tab` to move between results and controls.
3. Press `Enter` or `Space` on a view or element button to open it. Use **Close details** to dismiss the details panel.

Use **Zoom in**, **Zoom out** and **Fit diagram** to adjust the diagram. Open **Diagram tools** to switch between light and dark themes. Browser zoom also enlarges the surrounding controls and text.

## Read connections as text

The diagram uses position and connecting lines to show relationships. Moving nodes requires a pointer. If the diagram is difficult to navigate with a keyboard or screen reader, the [command line](docs/cli.md) provides another way to inspect the model.

After [installing ArchiYAML](docs/installation.md), run these commands from the repository root to explore the Google example.

```sh
archiyaml list object example/google/google.yaml --format yaml
archiyaml neighbors task-search --file example/google/google.yaml --format yaml
```

The first command lists elements with their IDs. The second shows direct connections for `task-search`. To inspect your own model, replace the file path and use an ID from your element list.

## Report an accessibility barrier

[Open an accessibility issue](https://github.com/Endeavoury/ArchiYAML/issues/new?template=bug_report.md&title=Accessibility%3A%20). Describe what you tried to do, where you got stuck and what you expected. If relevant, include your ArchiYAML version, browser, operating system and assistive technology.

Issues are public. Use a [sample model](docs/examples.md) and remove private information from screenshots or logs. [Report security concerns privately](SECURITY.md#report-a-vulnerability).
