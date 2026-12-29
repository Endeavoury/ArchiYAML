# Draft a model with ArchiYAML Chat

Describe an architecture in the terminal, ask follow-up questions and review a validated YAML draft. Chat can start from an empty session or a model you explicitly select.

[Install ArchiYAML](installation.md) 2.7.0 or later. Run `archiyaml --version` to check your installation.

## Connect a provider

Run the following command. The first session opens setup automatically.

```sh
archiyaml chat
```

The development version adds a model picker. In the 2.7.0 release, enter the model ID manually.

1. Choose a provider. For a compatible server, enter the API base URL.
2. Chat reads the provider's API key variable or prompts for a hidden session key. Local HTTP servers can run without one.
3. Choose a model by number or exact ID. Type part of a name to filter the results. Use `/next` and `/prev` to move between pages and `/all` to clear the filter.

The picker requests the provider's catalog with your key. It filters known non-chat models. Providers can list models that require additional permissions or a different API. Setup sends no chat prompt. If the server does not support listing models or your key lacks listing permission, you can enter an ID manually.

Run setup again to change the saved default. Inside a chat, use `/model` to choose another model from the same provider for this session. Your conversation and draft carry over.

```sh
archiyaml chat setup
```

| Provider | API key variable | API format |
| --- | --- | --- |
| OpenAI (ChatGPT models) | `OPENAI_API_KEY` | [Chat Completions](https://platform.openai.com/docs/api-reference/chat/create) |
| Anthropic Claude | `ANTHROPIC_API_KEY` | [Messages](https://platform.claude.com/docs/en/api/messages/create) |
| Google Gemini | `GEMINI_API_KEY` | [OpenAI compatibility](https://ai.google.dev/gemini-api/docs/openai) |
| Other compatible endpoints | `ARCHIYAML_CHAT_API_KEY` | Chat Completions |

Use an API key from the selected provider. You can set the environment variable before launching the CLI or enter a hidden key for the current interactive session. Chat stores the provider, model ID and optional base URL in `$XDG_CONFIG_HOME/archiyaml/chat.json` (by default `~/.config/archiyaml/chat.json`). It never writes the key or conversation to this file.

For a compatible server, enter the base URL including the API version, such as `http://localhost:11434/v1`. Chat appends `/chat/completions`. Plain HTTP is supported only on loopback. A local HTTP server can run without a key. Choose a model that can return complete JSON objects.

## Create and refine a project

Try this prompt in the chat session.

> Model an order tracking application service that serves the order fulfillment business process. Include one view with both elements and the serving relationship.

Then refine the draft.

> Add a technology node that realizes the service and a second deployment view. Keep the existing IDs.

Chat checks each proposed model against the ArchiYAML schema and strict relationship rules. It can ask the provider to fix an invalid proposal up to twice. If the corrections fail, the last valid draft remains available. Check the architectural assumptions yourself before saving.

| Chat command | Result |
| --- | --- |
| `/model` | Refresh the provider list and switch models for this session (development version). |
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

For authentication errors, check the key variable and account permissions. If the endpoint or model is unavailable, confirm the model ID and run `archiyaml chat setup` again. For a large model, start with a smaller scope to stay within the provider's context and output limits.
