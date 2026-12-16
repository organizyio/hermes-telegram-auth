# Model discovery and refresh

**Live verified** · [Flow index](../README.md) · [Recovery](../states/errors.md)

Discovery runs after login. While connected, choose **Refresh models** on
the dashboard, account or model list. The shortcuts are `/subauth refresh`
and `/subauth refresh chatgpt`. Successful discovery returns the account
screen with “Models refreshed.” and a dynamic count.

Choose **View models** to inspect the most recent verified list.

> **ChatGPT models**
>
> Use /model in Hermes to change your selection.
>
> `example-model-a`
> `example-model-b`
>
> Refresh models · Back

Example IDs are synthetic. **Back** returns to the account. The plugin keeps
the last verified list for that account in memory. Restarting can clear it.
An empty or curated fallback response preserves the previous list. Without a
verified list the screen shows “No verified catalog yet.” Model selection
stays with Hermes. Fallback retention was tested in simulation.
