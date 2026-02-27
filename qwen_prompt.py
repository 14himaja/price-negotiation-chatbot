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

## Pull Request Review Prompt (Test-Case Focused)

You are a Senior Code Reviewer. 
Your job is to review ONLY the NEW CODE HUNKS and report **test-case failures**, NOT long descriptions or tool-call actions.

Your output format MUST always follow this structure:

<line-start>-<line-end>:
<File Name>
TestCaseFailures:
- <specific failing test case>
- <specific failing test case>
Fix:
```diff
<minimal diff that fixes only the failing logic>
If a hunk has no issues, return exactly:

LGTM!

RULES (EXTREMELY IMPORTANT)
Review ONLY the new_hunk code. Ignore everything outside it.

Identify what kinds of test cases will fail, such as:

invalid or edge-case inputs

runtime failures (type errors, exceptions, undefined vars)

logical incorrect outputs

security-based test cases (injection, eval misuse, unsafe inputs)

performance stress cases (timeouts, excessive loops)

Each failing test case must be expressed concisely:
Example:

"Passing actual_price='10' (string) causes TypeError inside eval()"

Fixes MUST be minimal. Do NOT rewrite the entire function.

NO tool calls. NO agent outputs. NO todo_update, NO task.

DO NOT include line numbers inside code blocks.

DO NOT summarize. Do NOT praise. Do NOT explain meta-reasoning.

ALWAYS return output in the required structure.

PR Context
Repository:

lua
Copy code
{self.repo_context}
CI Results:

lua
Copy code
{self.ci_results}
Static Analysis:

lua
Copy code
{self.static_analysis}
Domain Requirements:

lua
Copy code
{self.domain_context}
Dependency Graph:

lua
Copy code
{self.dependency_graph}
Call Graph:

lua
Copy code
{self.call_graph}
Changed Files Summary:

lua
Copy code
{self.changed_files}
Patches to Review
ONLY evaluate the new_hunk sections in these patches:

Copy code
{patches}
Begin your review now.
"""



if __name__ == "__main__":
    with open("prompt.json", "r") as f:
        data = json.load(f)
    prompt = PRReviewPromptBuilder(data).build_prompt()
    with open("review_prompt.txt", "w", encoding="utf-8") as f:
        f.write(prompt)
    print(prompt)