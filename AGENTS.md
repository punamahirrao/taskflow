# Repository working rules

## Strictly local work

- Perform work only in the local workspace by default. This is the user's explicit preference.
- Local file edits, inspections, builds, and tests are allowed within the requested task.
- Do not push commits, force-push, rewrite remote history, change remote branches or tags, create pull requests, publish, deploy, upload workspace data, or modify any remote service without explicit approval for that specific operation.
- Do not automatically fetch, pull, clone, or synchronize remote repositories. Ask for explicit approval before contacting a remote repository.
- A request mentioning GitHub, remote cleanup, or deployment is not approval to execute remote operations. Prepare the local changes and explain the proposed remote operation first.
- Never infer permission to push from permission to edit files, fix an issue, run tests, or prepare a change.
- Create local commits or rewrite local Git history only when explicitly requested.
- Keep local databases, secrets, and environment files on this machine and out of Git tracking.
- If completing a task requires a remote operation, stop before that operation and request explicit approval. Approval applies only to the stated operation, not future tasks.
- Report accurately whether changes are local, committed, or pushed. Never claim a remote change was completed when only local work was authorized.
