# Draft a model with ArchiYAML Chat

Describe an architecture in the terminal, ask follow-up questions and review a validated YAML draft. Chat can start from an empty session or a model you explicitly select.

[Install ArchiYAML](installation.md) 2.7.0 or later. Run `archiyaml --version` to check your installation.

## Connect a provider

Run the following command. The first session opens setup automatically.

```sh
archiyaml chat
```

In **2.7.1**, choose your provider and model during setup. If you have 2.7.0, enter the model ID manually or [upgrade to 2.7.1](installation.md#desktop-downloads) to use the picker.

1. Choose OpenAI, Claude, Gemini or an OpenAI-compatible server. For a compatible server, enter the API base URL.
2. Chat reads the provider's API key from the environment. If the variable is missing for an HTTPS endpoint, enter a hidden key when prompted.
3. Choose a model by number or exact ID. Chat saves your selection and starts the conversation. Setup requests the provider's catalog without sending a chat prompt.

### Change the saved default

Run this command in your terminal to repeat setup. It saves the selected provider and model, then exits. Start a new session with `archiyaml chat`.

```sh
archiyaml chat setup
```

### Switch models during a conversation

Type `/model` at the chat prompt. Chat refreshes the list using the current provider and key. Your next message goes to the selected model with the recent conversation and current draft. The next time you start chat, it uses your saved default.

Both commands use the same picker. For example, type `mini` to find model IDs containing that text, then enter the number shown beside the model you want. Results depend on your provider and account.

| Input at the model prompt | Action |
| --- | --- |
| A number such as `2` | Select the numbered entry in the current results. |
| An exact model ID | Select that model immediately. |
| Part of a model name | Filter the list, ignoring capitalization. |
| `/next` or `/prev` | Move through the results, 12 models at a time. |
| `/all` | Clear the filter and return to the first page. |

### API keys and endpoints

| Provider | API key variable | API format |
| --- | --- | --- |
| OpenAI (ChatGPT models) | `OPENAI_API_KEY` | [Chat Completions](https://platform.openai.com/docs/api-reference/chat/create) |
| Anthropic Claude | `ANTHROPIC_API_KEY` | [Messages](https://platform.claude.com/docs/en/api/messages/create) |
| Google Gemini | `GEMINI_API_KEY` | [OpenAI compatibility](https://ai.google.dev/gemini-api/docs/openai) |
| Other compatible endpoints | `ARCHIYAML_CHAT_API_KEY` | Chat Completions |

Use an API key from the selected provider. You can set the environment variable before launching the CLI or enter a hidden key for the current interactive session. Chat stores the provider, model ID and optional base URL in `$XDG_CONFIG_HOME/archiyaml/chat.json` (by default `~/.config/archiyaml/chat.json`). It never writes the key or conversation to this file.

For a compatible server, enter the base URL including the API version, such as `http://localhost:11434/v1`. Chat requests `/models` for discovery and sends messages to `/chat/completions`. Plain HTTP is supported only on loopback. A local HTTP server can run without a key. Choose a model that can return complete JSON objects.

## Create and refine a project

Try this prompt in the chat session.

> Model an order tracking application service that serves the order fulfillment business process. Include one view with both elements and the serving relationship.

Then refine the draft.

> Add a technology node that realizes the service and a second deployment view. Keep the existing IDs.

Chat checks each proposed model against the ArchiYAML schema and strict relationship rules. It can ask the provider to fix an invalid proposal up to twice. If the corrections fail, the last valid draft remains available. Check the architectural assumptions yourself before saving.

| Chat command | Result |
| --- | --- |
| `/model` | Choose a different model for this session in 2.7.1 or later. |
| `/show` | Preview the current model as YAML. |
| `/diff` | Review changes from the previous draft. |
| `/undo` | Restore the previous draft and its conversation context. |
| `/save orders` | Create `orders/architecture.yaml` and one file per element in `orders/elements/`. |
| `/clear` | Drop the conversation and draft from the current session. |
| `/help` | Display available commands. |
| `/quit` | Leave chat. Unsaved drafts are discarded. |

After saving to `orders`, quit chat and validate the generated files.

```sh
archiyaml validate orders/architecture.yaml --strict
```

## Work from an existing model

```sh
archiyaml chat --file orders/architecture.yaml --output orders-revised
```

Review the destination and confirm before sharing the resolved model. Type `/save` to write the draft to `orders-revised`. Without `--output`, the default is `chat-model`. Save always requires a new directory. You can continue refining a saved project and use `/save another-directory` to keep both versions.

## Privacy and troubleshooting

Chat sends your prompt, recent conversation, the current draft and any validation feedback to the selected endpoint. The model may contain private descriptions, properties and links. Review that data and your provider's retention terms before sending it. Each correction is an additional API request and may incur costs.

| Symptom | What to check |
| --- | --- |
| The picker asks for an ID manually | The server may not support model discovery, or the key may lack permission to list models. Enter the exact chat model ID from your provider. |
| Authentication fails | Check the environment variable for the selected provider. A rejected key leaves the previous settings intact. |
| A listed model rejects a prompt | Chat filters known non-chat models, but the catalog can include models that need additional access or a different API. Use `/model` to select another model. |
| A draft exceeds the provider's limits | Start with one view and a few related elements, then refine the draft in smaller steps. |
