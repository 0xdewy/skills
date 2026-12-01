#!/usr/bin/env python3
"""List the open pull requests that need the signed-in GitHub user.

Reads GitHub through `gh api graphql`, or a saved response with --input.
"""
import argparse
import json
import subprocess
import sys

# One page of ~36 PRs times out (HTTP 502) computing merge state; 20 is safe.
QUERY = """
query($mine: String!, $asked: String!, $after: String) {
  mine: search(query: $mine, type: ISSUE, first: 20, after: $after) {
    issueCount
    pageInfo { hasNextPage endCursor }
    nodes { ... on PullRequest {
      url title isDraft mergeable mergeStateStatus reviewDecision
      commits(last: 1) { nodes { commit { statusCheckRollup { state } } } }
      reviewThreads(first: 100) { nodes { isResolved } }
    } }
  }
  asked: search(query: $asked, type: ISSUE, first: 100) {
    issueCount
    nodes { ... on PullRequest { url title } }
  }
}
"""

# Printed in this order: what blocks other people first.
GROUPS = [
    ("review", "Review requested from you"),
    ("changes", "Changes requested on your PR"),
    ("threads", "Unresolved review threads"),
    ("conflict", "Conflicts with the base branch"),
    ("checks", "Checks failing"),
    ("behind", "Behind the base branch"),
    ("merge", "Approved and ready to merge"),
]


def reasons(pr):
    """Return the group keys that apply to one of the user's own PRs."""
    found = []
    if pr.get("reviewDecision") == "CHANGES_REQUESTED":
        found.append("changes")
    open_threads = sum(1 for t in pr["reviewThreads"]["nodes"] if not t["isResolved"])
    if open_threads:
        found.append("threads")
    if pr.get("mergeable") == "CONFLICTING":
        found.append("conflict")
    commits = pr["commits"]["nodes"]
    rollup = (commits[0]["commit"].get("statusCheckRollup") or {}) if commits else {}
    if rollup.get("state") in ("FAILURE", "ERROR"):
        found.append("checks")
    if pr.get("mergeStateStatus") == "BEHIND":
        found.append("behind")
    if pr.get("reviewDecision") == "APPROVED" and not found and not pr.get("isDraft"):
        found.append("merge")
    return found


def report(data):
    groups = {key: [] for key, _ in GROUPS}
    for pr in data["asked"]["nodes"]:
        groups["review"].append(pr)
    mine = data["mine"]["nodes"]
    for pr in mine:
        for key in reasons(pr):
            groups[key].append(pr)
    lines = []
    for key, title in GROUPS:
        if not groups[key]:
            continue
        lines.append(f"{title} ({len(groups[key])})")
        for pr in groups[key]:
            draft = " [draft]" if pr.get("isDraft") else ""
            lines.append(f"  {pr['url']}{draft}  {pr['title']}")
        lines.append("")
    own = {pr["url"] for key, prs in groups.items() if key != "review" for pr in prs}
    lines.append(
        f"{len(own)} of your {len(mine)} open PRs need you; "
        f"{len(groups['review'])} from others wait for your review."
    )
    unknown = sum(1 for pr in mine if pr.get("mergeable") == "UNKNOWN")
    if unknown:
        lines.append(f"GitHub has not computed conflicts for {unknown} yet; run again in a minute.")
    for part in ("mine", "asked"):
        if data[part]["issueCount"] > len(data[part]["nodes"]):
            lines.append(f"Only the first {len(data[part]['nodes'])} of {data[part]['issueCount']} were checked.")
    return "\n".join(lines)


def fetch(org, after):
    scope = "is:pr is:open archived:false" + (f" org:{org}" if org else "")
    command = ["gh", "api", "graphql", "-f", f"query={QUERY}",
               "-f", f"mine={scope} author:@me", "-f", f"asked={scope} review-requested:@me"]
    if after:
        command += ["-f", f"after={after}"]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:  # GitHub sometimes returns an empty body once
        result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"gh failed: {result.stderr.strip()}")
    return json.loads(result.stdout)["data"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", help="saved GraphQL response to read instead of calling gh")
    parser.add_argument("--org", help="only PRs in this GitHub organization")
    args = parser.parse_args()
    if args.input:
        with open(args.input) as handle:
            data = json.load(handle)["data"]
    else:
        data = fetch(args.org, None)
        while data["mine"]["pageInfo"]["hasNextPage"]:
            page = fetch(args.org, data["mine"]["pageInfo"]["endCursor"])
            data["mine"]["nodes"] += page["mine"]["nodes"]
            data["mine"]["pageInfo"] = page["mine"]["pageInfo"]
    print(report(data))


if __name__ == "__main__":
    main()
