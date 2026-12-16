# Navigation

```mermaid
flowchart TD
    Start["/subauth"] --> Menu["AI subscriptions"]
    Menu -->|ChatGPT Plus / Pro| State{Connected?}
    State -->|No| Out["ChatGPT Plus / Pro"]
    State -->|Yes| In["ChatGPT connected"]
    Out -->|Sign in with ChatGPT| Device["Sign in to ChatGPT"]
    Device -->|Cancel sign-in| Out
    Device -->|Approval and model discovery| In
    Device -->|Expiry or failure| Out
    In -->|View models| Models["ChatGPT models"]
    Models -->|Back or Refresh models| In
    In -->|Test connection or Refresh models| In
    Menu -->|Refresh models when connected| In
    In -->|Subscriptions| Menu
    Out -->|Subscriptions| Menu
    Menu -->|Close| End["Dashboard dismissed"]
```

The disabled Claude row has no transition. Copy code stays on the current
screen. Open OpenAI leaves the chat for browser approval. The watcher
completes the flow without a status command. [Recovery](states/errors.md)
covers stale buttons and interrupted sessions.
