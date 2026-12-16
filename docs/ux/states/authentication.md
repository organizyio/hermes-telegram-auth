# Authentication states

| State | What the owner sees | Transition |
| --- | --- | --- |
| Signed out | ChatGPT Plus / Pro | Sign in starts one attempt |
| Waiting | Device prompt and Cancel keyboard | Approve externally, cancel or wait for expiry |
| Completing | Prompt may remain while discovery runs | Worker saves only after rechecking the attempt and scope |
| Connected | ChatGPT connected | View models, refresh or explicitly test |
| Connected without catalog | Model catalog unavailable | Retry Refresh models |
| Cancelled | ChatGPT sign-in cancelled. | Start a fresh attempt |
| Failed or expired | Generic failure | Follow [recovery](errors.md) |

The [attempt fence](../../../auth_sessions.py) refuses cancelled or expired
commits. An existing connection is independent of a new test request.
An authorization change can suppress further messages to the prior owner.
