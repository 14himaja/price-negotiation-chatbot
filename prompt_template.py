import json
from typing import List, Dict, Any


class PRReviewPromptBuilder:
    """
    Generates a fully formatted PR Review Prompt
    from LeetDev/Synxa APRA preprocessed submission JSON.
    """

    def __init__(self, data: Dict[str, Any]):
        self.repo_context = data.get("repo_context")
        self.ci_results = data.get("ci_results")
        self.static_analysis = data.get("static_analysis")
        self.domain_context = data.get("domain_context")
        self.dependency_graph = data.get("dependency_graph")
        self.call_graph = data.get("call_graph")
        self.changed_files = data.get("changed_files")
        self.diff_hunks = data.get("diff_hunks")

    def _generate_patches(self) -> str:
        """Convert diff hunks JSON into formatted diff blocks."""
        patch_blocks: List[str] = []

        for hunk in self.diff_hunks:
            file_path = hunk["file_path"]
            new_code = hunk["new_code"]
            old_code = hunk["old_code"]

            block = f"""### Changes made to `{file_path}`
---new_hunk---
{new_code}
---old_hunk---
{old_code}
---end_change_section---
"""
            patch_blocks.append(block)

        return "\n".join(patch_blocks)

    def build_prompt(self) -> str:
        """Builds and returns the full PR Review prompt."""
        patches = self._generate_patches()

        return f"""

## Pull Request Review Prompt

### PR Context

Use the following structured metadata to understand the submission. This metadata represents the complete context for the changes being reviewed, including repository structure, CI outputs, diff hunks, static analysis, domain requirements, dependency graph, and call graph.

### Repository Context

```
{self.repo_context}
```

### CI Results

```
{self.ci_results}
```

### Static Analysis

```
{self.static_analysis}
```

### Domain Requirements

```
{self.domain_context}
```

### Dependency Graph

```
{self.dependency_graph}
```

### Call Graph

```
{self.call_graph}
```

### Changed Files Summary

```
{self.changed_files}
```

### Diff Hunks

```
{self.diff_hunks}
```

### Instructions for Review

Provide a precise, file‑and‑hunk‑level review of the new changes. Your goal is to focus strictly on issues observable in the new hunks, using all provided contextual information.

Follow these rules:

1. **Review only the new hunks**, not full files.
2. **Identify issues such as:**

   * logic flaws
   * security risks
   * missing validation
   * inconsistent error handling
   * unsafe DB interactions
   * weak input sanitization
   * performance regressions
   * testability gaps
3. **When reporting an issue:**

   * Reference exact line ranges from the new hunk.
   * Provide a clear explanation.
   * Include a proposed fix using a `diff` code block.
4. **If no issue exists for a particular line range:**
   Respond with **`LGTM!`** for that range.
5. **Do not write summaries, praises, or meta commentary.**
6. **Do not reference external tools or templates.**
7. Proposed fix snippets must replace only the exact range being commented on.
8. Code blocks must use correct language identifiers.
9. Do not include line numbers inside fenced code blocks.

### Output Format

For each hunk:

```
<start>-<end>:
<File Name>
<issue or LGTM!>
<optional diff fix>
---
```

Begin your review now using the patches provided below.

### Patches to Review

```
{patches}
```

"""



if __name__ == "__main__":
    with open("prompt.json", "r") as f:
        data = json.load(f)
    prompt = PRReviewPromptBuilder(data).build_prompt()
    with open("review_prompt.txt", "w", encoding="utf-8") as f:
        f.write(prompt)
    print(prompt)