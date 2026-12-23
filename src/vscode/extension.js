const vscode = require("vscode");
const { LanguageClient } = require("vscode-languageclient/node");
const { spawn } = require("node:child_process");
const path = require("node:path");
let client;
function activate(context) {
  const selector = [
    "**/architecture.yaml",
    "**/elements/*.yaml",
    "**/*.archiyaml.yaml",
  ].map((pattern) => ({ scheme: "file", language: "yaml", pattern }));
  client = new LanguageClient(
    "archiyaml",
    "ArchiYAML",
    { command: "archiyaml", args: ["lsp"] },
    { documentSelector: selector },
  );
  const previews = new Map();
  context.subscriptions.push(
    client,
    {
      dispose() {
        for (const child of previews.values()) child.kill();
      },
    },
    vscode.commands.registerCommand("archiyaml.preview", async () => {
      const doc = vscode.window.activeTextEditor?.document;
      if (!doc || doc.uri.scheme !== "file" || !doc.fileName.endsWith(".yaml"))
        return vscode.window.showWarningMessage(
          "Open an ArchiYAML manifest first.",
        );
      if (doc.isDirty && !(await doc.save())) return;
      const dir = path.dirname(doc.fileName);
      const file =
        path.basename(dir) === "elements"
          ? path.join(dir, "..", "architecture.yaml")
          : doc.fileName;
      previews.get(file)?.kill();
      const child = spawn(
        "archiyaml",
        ["watch", "--file", file, "--browser", "--port", "0"],
        { stdio: ["ignore", "ignore", "pipe"] },
      );
      previews.set(file, child);
      let errors = "";
      child.stderr.on(
        "data",
        (chunk) => (errors = (errors + chunk).slice(-1800)),
      );
      child.once("error", (err) => vscode.window.showErrorMessage(err.message));
      child.once("close", (code) => {
        if (previews.get(file) === child) previews.delete(file);
        if (code > 0)
          vscode.window.showErrorMessage(errors || "Preview failed");
      });
    }),
  );
  return client.start();
}
module.exports = { activate };
