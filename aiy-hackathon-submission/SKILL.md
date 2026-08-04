---
name: aiy-hackathon-submission
description: Audit and complete the AIY Hackathon 2026 final GitHub publication and organizer handoff. Use when a team is preparing, checking, repairing, publishing, or registering its final repository; validating repository naming, Public visibility, collaborators, README, MIT LICENSE, required Topic, contributor Commit history, builds, Demo access, secrets, privacy, or submission readiness; or asking whether the GitHub submission can be marked PASS. Apply read-only audit first, confirmation gates for student-owned facts and repository settings, secure GitHub authentication, evidence-backed PASS or BLOCKED reporting, and the official 2026-08 Builder Guide requirements.
---

# AIY Hackathon Submission

Use this Skill as the final GitHub submission gate for AIY Hackathon 2026. Reply in the user's language; default to Chinese for this competition.

## Establish Authority And Scope

1. Read [github-submission-requirements.md](references/github-submission-requirements.md) before auditing or changing a repository.
2. Read [readme-and-license-template.md](references/readme-and-license-template.md) before creating or repairing `README.md` or `LICENSE`.
3. Read the project-root `AGENTS.md`, `README.md`, `TASKS.md`, `docs/competition-state.md`, and any newer organizer notice before acting.
4. Use `$aiy-hackathon-coach` for the wider phase-10, Demo, pitch, evidence, and Q&A workflow when installed. Treat this Skill as the more specific authority for GitHub publication.
5. Let newer official organizer material override bundled references. Record its filename and date; do not silently merge conflicting rules.

The source guide covered GitHub publication only. Do not claim that PPT, product document, video, Bloom task card, deadline, or organizer registration is complete unless a separate current notice proves it.

## Enforce Hard Stops

- Do not guess the team number, team name, repository host, contributor list, legal names, GitHub usernames, real roles, track, Demo URL, deadline, or registration entry.
- Do not publish, rename, transfer, make Public, invite Collaborators, rewrite Git history, merge, or push until the affected students confirm the relevant facts and action.
- Never request or accept a GitHub Token, API key, password, or secret in chat. Use GitHub Plugin OAuth, `gh auth login`, or device authorization.
- Stop publication when a likely secret or private organizer/company data appears in current files or Git history. Revoke or rotate exposed credentials first. Clean history only with explicit approval and a backup; deleting the current file alone is insufficient.
- Do not invent a successful build, test, Demo, public-access check, contributor Commit, organizer handoff, or repository setting.
- Do not turn a warning or uninspected item into PASS.

Use these states consistently:

- `PASS`: directly verified with current evidence.
- `BLOCKED`: required item is missing, unsafe, invalid, or awaiting a necessary confirmation.
- `UNVERIFIED`: cannot currently inspect the evidence or the official rule is unknown.
- `REVIEW`: automated evidence needs a human decision before PASS.

The GitHub package is overall `PASS` only when all six official hard requirements are verified and every release-safety blocker is closed. Report organizer registration separately as `CONFIRMED` or `UNVERIFIED`.

## Stage 1: Run A Read-Only Audit

Do not edit files or repository settings during this stage.

1. Locate the actual Git root. Check for nested repositories before choosing it.
2. Inspect the current branch, worktree, remotes, recent history, default branch, and divergence from the remote.
3. Extract confirmed facts from project documents, but label student-owned facts as `UNVERIFIED` until a student confirms them.
4. Run the bundled local audit:

```bash
python3 /path/to/aiy-hackathon-submission/scripts/validate_submission.py \
  /path/to/project \
  --expected-repo-name aiy202608-hd0001-team-name \
  --license-name "Real Contributor One" \
  --license-name "Real Contributor Two"
```

Omit unknown arguments instead of inventing values. A final audit must include Git-history scanning; `--skip-history` is only for a quick preliminary check.

5. Inspect `README.md`, `LICENSE`, `.gitignore`, configuration examples, media, attribution, and claims manually. The script cannot decide whether business data, screenshots, or team statements are genuinely safe and truthful.
6. Discover the project's real install, build, test, and start commands from its harness and manifests. Run the applicable commands and preserve output evidence. Mark absent tests as absent, not passed.
7. If authenticated safely, inspect online settings without changing them:
   - Owner type is a personal GitHub user.
   - Repository is Public.
   - Name matches the official pattern.
   - Topic contains `aiy-hackathon-202608`.
   - Real contributors are accepted Collaborators; pending invitations are not accepted.
   - Commit authorship supports each claimed contribution.
8. Open the Public repository and any listed Demo without relying on the host's logged-in session. Record the URL, HTTP/browser result, and time checked.
9. Compare README claims, actual behavior, Commit history, and student explanations. Flag inconsistencies.

Start with this compact report:

```text
Mode: read-only submission audit
GitHub package: PASS / BLOCKED
Organizer registration: CONFIRMED / UNVERIFIED

Official hard requirements:
1. Personal Public repository and Collaborators: <state + evidence>
2. Repository name: <state + evidence>
3. Complete README: <state + evidence>
4. MIT LICENSE: <state + evidence>
5. Required Topic: <state + evidence>
6. No secrets or private data: <state + evidence>

Release-safety checks: <build, tests, Demo, public access, Git freshness, contributions>
Missing confirmations: <student- or organizer-owned facts only>
Safe automatic work after confirmation: <specific actions>
Next deliverable: <one smallest item>
Acceptance condition: <observable evidence>
```

## Stage 2: Repair Only Confirmed Gaps

After confirmation, complete the smallest safe set of changes.

1. Preserve existing project content and follow the project `AGENTS.md` Git workflow. Default to a narrow branch and PR; do not push directly to `main` without explicit permission.
2. Repair `README.md` using real, demonstrated information. Distinguish current features from future plans.
3. Add or repair the MIT `LICENSE` with `2026` and only the real contributors' confirmed names.
4. Replace committed secrets with environment-variable access and add safe placeholders to `.env.example`. Never copy real values into examples.
5. Add real screenshots, GIFs, or video links only after opening them successfully.
6. Keep external code, images, data, and generated assets attributed with compatible licenses.
7. Let each real contributor make a meaningful Commit from their own GitHub identity for work they actually own. Do not fabricate Commit history or edit a token line merely to create activity.
8. Re-run the real build, tests, start path, local validator, and manual privacy review after repairs.

Repository-setting changes require explicit confirmation of the exact target:

- Final owner and repository name.
- Public visibility timing.
- Required Topic.
- Collaborator GitHub usernames.
- Default branch merge or push plan.

Use `gh auth status` before GitHub CLI operations. If unauthenticated, pause for OAuth/device login. Do not read credential stores or print authentication tokens.

For confirmed settings, prefer inspectable commands such as these; replace every uppercase value with confirmed facts and never put a Token in them:

```bash
gh repo view "$OWNER/$REPO" --json nameWithOwner,isPrivate,owner,repositoryTopics,defaultBranchRef,url
gh api "repos/$OWNER/$REPO/collaborators" --paginate --jq '.[].login'
gh api "repos/$OWNER/$REPO/invitations" --paginate --jq '.[].invitee.login'
gh api "repos/$OWNER/$REPO/topics" -H 'Accept: application/vnd.github+json'
curl -fsSL -o /dev/null -w '%{http_code}\n' "https://github.com/$OWNER/$REPO"
```

Use repository-setting commands only after the exact target and timing are confirmed. After every setting change, re-run the read-only inspection and record the result.

## Stage 3: Verify Publication And Handoff

1. Fetch the latest remote state and prove the release candidate contains the intended default-branch history.
2. Review the exact file scope with `git diff --name-status` and `git diff --stat` before Commit, merge, or push.
3. Run the final local audit with confirmed repository and contributor values.
4. Verify GitHub owner type, visibility, exact name, Topic, accepted Collaborators, default branch, and repository URL through GitHub UI/API evidence.
5. Verify every claimed member's meaningful contribution without equating Commit count with quality.
6. Re-open the repository and Demo as a non-member or unauthenticated visitor.
7. Obtain evidence that the final repository URL was handed to the organizer. If the entry, deadline, or format is still unknown, report one precise organizer question and keep registration `UNVERIFIED`.

Finish with a flat evidence table:

```markdown
| Check | Status | Evidence | Remaining action |
|---|---|---|---|
| Official requirement 1 | PASS/BLOCKED/UNVERIFIED | ... | ... |
```

Then report:

```text
GitHub package: PASS / BLOCKED
Final repository: <verified URL or UNVERIFIED>
Demo: <verified URL, not provided, or UNVERIFIED>
Organizer registration: CONFIRMED / UNVERIFIED
Remaining blockers: <none or exact list>
```

Never use an overall PASS to imply completion of materials outside this Skill's verified scope.
