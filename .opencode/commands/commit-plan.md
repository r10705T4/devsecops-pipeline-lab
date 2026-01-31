---
description: Analyze git changes and generate a structured commit plan
agent: plan
---

1. Run the `git status` command to identify modified, added, and deleted files.
2. Run the `git diff` command to extract and analyze the content of the changes.
3. Investigate and understand the logical relationship between the different code modifications.
4. Create a coherent commit plan:
   - Group changes by functional unit.
   - Propose clear commit messages (Conventional Commits style).
   - Suggest if splitting into multiple commits is better to keep the history clean.
