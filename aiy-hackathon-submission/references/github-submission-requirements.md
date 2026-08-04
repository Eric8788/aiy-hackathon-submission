# AIY Hackathon 2026 GitHub Submission Requirements

## Source And Scope

Source: `AIY Hackathon 2026 GitHub发布与提交要求_选手版V2.0_2026-08-03.pdf`

The organizer guide is a GitHub publication guide. It does not establish the final deadline, registration form, PPT format, product-document format, Demo-video format, Bloom task-card requirement, or source-code reuse boundary.

## Six Official Hard Requirements

1. Put the main repository under one participating student's personal GitHub account, set it to **Public**, and add every real team member as a Collaborator.
2. Name it `aiy202608-团队编号-队名`, entirely lowercase and hyphenated. Example: `aiy202608-hd0001-team-nova`.
3. Put a complete `README.md` at the repository root. Describe the project, real Demo, and truthful team responsibilities.
4. Put a standard MIT `LICENSE` at the repository root. Use `Copyright (c) 2026 [real contributors]`.
5. Add the repository Topic `aiy-hackathon-202608`.
6. Do not include keys, passwords, Tokens, or problem-company private data. Use placeholders for example configuration.

## Repository Naming

Organizer team-code prefixes:

- `MD`: middle-school group.
- `HD`: high-school group.
- `AD`: university group.

The organizer assigns a two-letter and four-digit team number such as `HD0001`. Lowercase it inside the repository name.

Validation regex:

```text
^aiy202608-(md|hd|ad)\d{4}-[a-z0-9]+(?:-[a-z0-9]+)*$
```

Do not guess the number or create a supposedly final repository before the number is confirmed.

## Facts Requiring Confirmation

| Fact | Required evidence |
|---|---|
| Team number | Current organizer assignment |
| Team-name slug | Student-approved lowercase ASCII/hyphen form |
| Project name and one-line promise | Student-approved, consistent with the working Demo |
| Track / problem company | Current official track choice |
| Repository host | Participating student's GitHub username |
| Real contributors | Confirmed names, GitHub usernames, and actual responsibilities |
| Demo media | A real screenshot, GIF, or video that opens |
| Online Demo | Optional; include only when publicly accessible |

Repository hosting does not grant sole ownership to the host. Credit all real contributors in README and LICENSE; do not credit non-participants.

## Official Guide Notes On Contribution

- Every real contributor should be added as a Collaborator and accept the invitation.
- Besides the host, each credited member should make at least one meaningful Commit through their own GitHub identity.
- Commit content should reflect work the member genuinely owns: code, design, research, testing, documentation, or presentation work.
- README responsibilities, Commit history, and students' answers should be consistent.
- Do not create meaningless edits solely to manufacture activity.

## Official Versus Internal Gates

The six items above are official hard requirements. The following are internal release-safety gates used to make those requirements defensible:

- Pull and inspect the latest remote default branch before publishing.
- Review the exact Commit/file scope.
- Run the real install, build, test, and start path applicable to the project.
- Scan both current publishable files and Git history for secrets.
- Manually review private data, screenshots, database exports, and organizer/company materials.
- Verify README claims against the current Demo.
- Verify the Public repository and any Demo without relying on the host's logged-in session.
- Preserve attribution and licenses for external assets and code.
- Record evidence of organizer handoff separately.

Internal gates must not be misrepresented as newly invented organizer rules. They exist to prevent a formally compliant-looking but broken, unsafe, or unverifiable submission.

## Safe GitHub Authentication

The organizer PDF shows a classic Personal Access Token in an AI-assisted route. Do not reproduce that unsafe interaction.

- Prefer GitHub Plugin OAuth, `gh auth login`, or GitHub device authorization.
- Never paste a Token into a Prompt, chat, shared document, screenshot, code file, shell history, or Commit.
- Never ask Codex to print stored credentials.
- If a credential was exposed, revoke or rotate it before continuing.
- If a credential entered Git history, obtain explicit approval before history rewriting, preserve a backup, clean every affected ref, and rescan.

Authentication method does not change the organizer's required repository outcome.

After the team confirms the target, use read-only checks such as:

```bash
gh repo view "$OWNER/$REPO" --json nameWithOwner,isPrivate,owner,repositoryTopics,defaultBranchRef,url
gh api "repos/$OWNER/$REPO/collaborators" --paginate --jq '.[].login'
gh api "repos/$OWNER/$REPO/invitations" --paginate --jq '.[].invitee.login'
gh api "repos/$OWNER/$REPO/topics" -H 'Accept: application/vnd.github+json'
curl -fsSL -o /dev/null -w '%{http_code}\n' "https://github.com/$OWNER/$REPO"
```

These commands inspect visibility, owner, Topic, accepted/pending Collaborators, and anonymous reachability. Setting changes require a separate confirmation and a second inspection.

## Unknown Until A New Official Notice Arrives

- Final submission deadline.
- Exact URL/form used to register the repository.
- Required timing for switching the repository to Public.
- Other required submission files and their formats.
- Rules for reusing pre-event code, prompts, templates, data, or assets.

Record each unknown and ask the organizer one precise question. Do not fill gaps with assumptions.
