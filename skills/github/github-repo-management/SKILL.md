---
name: github-repo-management
description: "Clone/create/fork repos; manage remotes, releases."
version: 1.1.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [GitHub, Repositories, Git, Releases, Secrets, Configuration]
    related_skills: [github-auth, github-pr-workflow, github-issues]
---

# GitHub Repository & Workflow Management

> This skill has absorbed content from `github-auth`, `github-code-review`, `github-issues`, and `github-pr-workflow`. Each subsection covers one GitHub domain.

**Contents:**
- §1-11: Repository management, releases, Actions, Gists (below)
- [§12: Authentication](#12-github-authentication)
- [§13: Issues](#13-issues)
- [§14: Code Review](#14-code-review)
- [§15: Pull Request Workflow](#15-pull-request-workflow)

Create, clone, fork, configure, and manage GitHub repositories. Each section shows `gh` first, then the `git` + `curl` fallback.

## Prerequisites

- Authenticated with GitHub (see `github-auth` skill)

### Setup

```bash
if command -v gh &>/dev/null && gh auth status &>/dev/null; then
  AUTH="gh"
else
  AUTH="git"
  if [ -z "$GITHUB_TOKEN" ]; then
    if [ -f ~/.hermes/.env ] && grep -q "^GITHUB_TOKEN=" ~/.hermes/.env; then
      GITHUB_TOKEN=$(grep "^GITHUB_TOKEN=" ~/.hermes/.env | head -1 | cut -d= -f2 | tr -d '\n\r')
    elif grep -q "github.com" ~/.git-credentials 2>/dev/null; then
      GITHUB_TOKEN=$(grep "github.com" ~/.git-credentials 2>/dev/null | head -1 | sed 's|https://[^:]*:\([^@]*\)@.*|\1|')
    fi
  fi
fi

# Get your GitHub username (needed for several operations)
if [ "$AUTH" = "gh" ]; then
  GH_USER=$(gh api user --jq '.login')
else
  GH_USER=$(curl -s -H "Authorization: token $GITHUB_TOKEN" https://api.github.com/user | python3 -c "import sys,json; print(json.load(sys.stdin)['login'])")
fi
```

If you're inside a repo already:

```bash
REMOTE_URL=$(git remote get-url origin)
OWNER_REPO=$(echo "$REMOTE_URL" | sed -E 's|.*github\.com[:/]||; s|\.git$||')
OWNER=$(echo "$OWNER_REPO" | cut -d/ -f1)
REPO=$(echo "$OWNER_REPO" | cut -d/ -f2)
```

---

## 1. Cloning Repositories

Cloning is pure `git` — works identically either way:

```bash
# Clone via HTTPS (works with credential helper or token-embedded URL)
git clone https://github.com/owner/repo-name.git

# Clone into a specific directory
git clone https://github.com/owner/repo-name.git ./my-local-dir

# Shallow clone (faster for large repos)
git clone --depth 1 https://github.com/owner/repo-name.git

# Clone a specific branch
git clone --branch develop https://github.com/owner/repo-name.git

# Clone via SSH (if SSH is configured)
git clone git@github.com:owner/repo-name.git
```

**With gh (shorthand):**

```bash
gh repo clone owner/repo-name
gh repo clone owner/repo-name -- --depth 1
```

## 2. Creating Repositories

**With gh:**

```bash
# Create a public repo and clone it
gh repo create my-new-project --public --clone

# Private, with description and license
gh repo create my-new-project --private --description "A useful tool" --license MIT --clone

# Under an organization
gh repo create my-org/my-new-project --public --clone

# From existing local directory
cd /path/to/existing/project
gh repo create my-project --source . --public --push
```

**With git + curl:**

```bash
# Create the remote repo via API
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/user/repos \
  -d '{
    "name": "my-new-project",
    "description": "A useful tool",
    "private": false,
    "auto_init": true,
    "license_template": "mit"
  }'

# Clone it
git clone https://github.com/$GH_USER/my-new-project.git
cd my-new-project

# -- OR -- push an existing local directory to the new repo
cd /path/to/existing/project
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/$GH_USER/my-new-project.git
git push -u origin main
```

To create under an organization:

```bash
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/orgs/my-org/repos \
  -d '{"name": "my-new-project", "private": false}'
```

### From a Template

**With gh:**

```bash
gh repo create my-new-app --template owner/template-repo --public --clone
```

**With curl:**

```bash
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/owner/template-repo/generate \
  -d '{"owner": "'"$GH_USER"'", "name": "my-new-app", "private": false}'
```

## 3. Forking Repositories

**With gh:**

```bash
gh repo fork owner/repo-name --clone
```

**With git + curl:**

```bash
# Create the fork via API
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/owner/repo-name/forks

# Wait a moment for GitHub to create it, then clone
sleep 3
git clone https://github.com/$GH_USER/repo-name.git
cd repo-name

# Add the original repo as "upstream" remote
git remote add upstream https://github.com/owner/repo-name.git
```

### Keeping a Fork in Sync

```bash
# Pure git — works everywhere
git fetch upstream
git checkout main
git merge upstream/main
git push origin main
```

**With gh (shortcut):**

```bash
gh repo sync $GH_USER/repo-name
```

## 4. Repository Information

**With gh:**

```bash
gh repo view owner/repo-name
gh repo list --limit 20
gh search repos "machine learning" --language python --sort stars
```

**With curl:**

```bash
# View repo details
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO \
  | python3 -c "
import sys, json
r = json.load(sys.stdin)
print(f\"Name: {r['full_name']}\")
print(f\"Description: {r['description']}\")
print(f\"Stars: {r['stargazers_count']}  Forks: {r['forks_count']}\")
print(f\"Default branch: {r['default_branch']}\")
print(f\"Language: {r['language']}\")"

# List your repos
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  "https://api.github.com/user/repos?per_page=20&sort=updated" \
  | python3 -c "
import sys, json
for r in json.load(sys.stdin):
    vis = 'private' if r['private'] else 'public'
    print(f\"  {r['full_name']:40}  {vis:8}  {r.get('language', ''):10}  ★{r['stargazers_count']}\")"

# Search repos
curl -s \
  "https://api.github.com/search/repositories?q=machine+learning+language:python&sort=stars&per_page=10" \
  | python3 -c "
import sys, json
for r in json.load(sys.stdin)['items']:
    print(f\"  {r['full_name']:40}  ★{r['stargazers_count']:6}  {r['description'][:60] if r['description'] else ''}\")"
```

## 5. Repository Settings

**With gh:**

```bash
gh repo edit --description "Updated description" --visibility public
gh repo edit --enable-wiki=false --enable-issues=true
gh repo edit --default-branch main
gh repo edit --add-topic "machine-learning,python"
gh repo edit --enable-auto-merge
```

**With curl:**

```bash
curl -s -X PATCH \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO \
  -d '{
    "description": "Updated description",
    "has_wiki": false,
    "has_issues": true,
    "allow_auto_merge": true
  }'

# Update topics
curl -s -X PUT \
  -H "Authorization: token $GITHUB_TOKEN" \
  -H "Accept: application/vnd.github.mercy-preview+json" \
  https://api.github.com/repos/$OWNER/$REPO/topics \
  -d '{"names": ["machine-learning", "python", "automation"]}'
```

## 6. Branch Protection

```bash
# View current protection
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/branches/main/protection

# Set up branch protection
curl -s -X PUT \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/branches/main/protection \
  -d '{
    "required_status_checks": {
      "strict": true,
      "contexts": ["ci/test", "ci/lint"]
    },
    "enforce_admins": false,
    "required_pull_request_reviews": {
      "required_approving_review_count": 1
    },
    "restrictions": null
  }'
```

## 7. Secrets Management (GitHub Actions)

**With gh:**

```bash
gh secret set API_KEY --body "your-secret-value"
gh secret set SSH_KEY < ~/.ssh/id_rsa
gh secret list
gh secret delete API_KEY
```

**With curl:**

Secrets require encryption with the repo's public key — more involved via API:

```bash
# Get the repo's public key for encrypting secrets
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/secrets/public-key

# Encrypt and set (requires Python with PyNaCl)
python3 -c "
from base64 import b64encode
from nacl import encoding, public
import json, sys

# Get the public key
key_id = '<key_id_from_above>'
public_key = '<base64_key_from_above>'

# Encrypt
sealed = public.SealedBox(
    public.PublicKey(public_key.encode('utf-8'), encoding.Base64Encoder)
).encrypt('your-secret-value'.encode('utf-8'))
print(json.dumps({
    'encrypted_value': b64encode(sealed).decode('utf-8'),
    'key_id': key_id
}))"

# Then PUT the encrypted secret
curl -s -X PUT \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/secrets/API_KEY \
  -d '<output from python script above>'

# List secrets (names only, values hidden)
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/secrets \
  | python3 -c "
import sys, json
for s in json.load(sys.stdin)['secrets']:
    print(f\"  {s['name']:30}  updated: {s['updated_at']}\")"
```

Note: For secrets, `gh secret set` is dramatically simpler. If setting secrets is needed and `gh` isn't available, recommend installing it for just that operation.

## 8. Releases

**With gh:**

```bash
gh release create v1.0.0 --title "v1.0.0" --generate-notes
gh release create v2.0.0-rc1 --draft --prerelease --generate-notes
gh release create v1.0.0 ./dist/binary --title "v1.0.0" --notes "Release notes"
gh release list
gh release download v1.0.0 --dir ./downloads
```

**With curl:**

```bash
# Create a release
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/releases \
  -d '{
    "tag_name": "v1.0.0",
    "name": "v1.0.0",
    "body": "## Changelog\n- Feature A\n- Bug fix B",
    "draft": false,
    "prerelease": false,
    "generate_release_notes": true
  }'

# List releases
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/releases \
  | python3 -c "
import sys, json
for r in json.load(sys.stdin):
    tag = r.get('tag_name', 'no tag')
    print(f\"  {tag:15}  {r['name']:30}  {'draft' if r['draft'] else 'published'}\")"

# Upload a release asset (binary file)
RELEASE_ID=<id_from_create_response>
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  -H "Content-Type: application/octet-stream" \
  "https://uploads.github.com/repos/$OWNER/$REPO/releases/$RELEASE_ID/assets?name=binary-amd64" \
  --data-binary @./dist/binary-amd64
```

## 9. GitHub Actions Workflows

**With gh:**

```bash
gh workflow list
gh run list --limit 10
gh run view <RUN_ID>
gh run view <RUN_ID> --log-failed
gh run rerun <RUN_ID>
gh run rerun <RUN_ID> --failed
gh workflow run ci.yml --ref main
gh workflow run deploy.yml -f environment=staging
```

**With curl:**

```bash
# List workflows
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/workflows \
  | python3 -c "
import sys, json
for w in json.load(sys.stdin)['workflows']:
    print(f\"  {w['id']:10}  {w['name']:30}  {w['state']}\")"

# List recent runs
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  "https://api.github.com/repos/$OWNER/$REPO/actions/runs?per_page=10" \
  | python3 -c "
import sys, json
for r in json.load(sys.stdin)['workflow_runs']:
    print(f\"  Run {r['id']}  {r['name']:30}  {r['conclusion'] or r['status']}\")"

# Download failed run logs
RUN_ID=<run_id>
curl -s -L \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/runs/$RUN_ID/logs \
  -o /tmp/ci-logs.zip
cd /tmp && unzip -o ci-logs.zip -d ci-logs

# Re-run a failed workflow
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/runs/$RUN_ID/rerun

# Re-run only failed jobs
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/runs/$RUN_ID/rerun-failed-jobs

# Trigger a workflow manually (workflow_dispatch)
WORKFLOW_ID=<workflow_id_or_filename>
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/workflows/$WORKFLOW_ID/dispatches \
  -d '{"ref": "main", "inputs": {"environment": "staging"}}'
```

## 10. Gists

**With gh:**

```bash
gh gist create script.py --public --desc "Useful script"
gh gist list
```

**With curl:**

```bash
# Create a gist
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/gists \
  -d '{
    "description": "Useful script",
    "public": true,
    "files": {
      "script.py": {"content": "print(\"hello\")"}
    }
  }'

# List your gists
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/gists \
  | python3 -c "
import sys, json
for g in json.load(sys.stdin):
    files = ', '.join(g['files'].keys())
    print(f\"  {g['id']}  {g['description'] or '(no desc)':40}  {files}\")"
```

## 11. Downloading and Installing Release Assets on Windows

When the user wants to install a desktop app from GitHub Releases (e.g., Hermes Desktop, Electron apps), use the portable version if available — it avoids writing to C:\Program Files and can be placed anywhere.

### Finding the Right Asset

```bash
# Get latest release info
curl -s "https://api.github.com/repos/owner/repo/releases/latest" | python -c "
import json,sys
d=json.load(sys.stdin)
print('Tag:', d.get('tag_name'))
for a in d.get('assets',[]):
    print(f\"  {a['name']:50s} {a['size']/1024/1024:.1f}MB\")
"
```

**Asset selection rules:**
- Windows: prefer `*-portable.exe` over `*-setup.exe` (portable = no installer, no registry writes)
- If no portable: use `*-setup.exe` but choose custom install path on D:\
- Always confirm with user before downloading large files (>50MB)

### Downloading on Windows (git-bash)

```bash
# Direct download to target directory
mkdir -p /d/AppName
curl -L -o /d/AppName/app.exe "https://github.com/owner/repo/releases/download/v1.0.0/app-portable.exe"
```

**Handling slow / unstable downloads:**

| Method | When to use | Command |
|--------|------------|---------|
| `curl -L -C -` | Resume partial download | `curl -L -C - -o /d/App/app.exe <url>` |
| VPN-enabled curl | Slow GitHub from China | Enable VPN first, then curl |
| Background curl | Very large files (100MB+) | `curl ... --retry 999 --retry-delay 30 --retry-max-time 7200 --max-time 7200` in background |
| Python urllib | Resume support | Use `Range` header for resume |
| Browser download | Fastest alternative | Open URL in browser manually when all CLI methods are slow |

**Prefers curl -C - (continue) for resume; VPN helps significantly when downloading from China.**

### Creating Desktop Shortcut

After placing the exe, create a shortcut. **Do NOT use PowerShell inline `-Command` with Chinese paths** — it fails with `ParserError`. Use a temporary file instead:

```python
import subprocess, os, tempfile
ps_script = '''$ws = New-Object -ComObject WScript.Shell
$sc = $ws.CreateShortcut([Environment]::GetFolderPath('Desktop') + '\\\\App.lnk')
$sc.TargetPath = 'D:\\\\AppName\\\\app.exe'
$sc.WorkingDirectory = 'D:\\\\AppName'
$sc.Save()
'''
ps_path = os.path.join(tempfile.gettempdir(), 'mklnk.ps1')
with open(ps_path, 'w', encoding='utf-8-sig') as f:
    f.write(ps_script)
subprocess.run(['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ps_path])
os.remove(ps_path)
```

### Pitfalls

- **Portable vs installer**: Portable exes can be placed on any drive and work immediately. Setup exes often force C:\Program Files.
- **User's hard rule**: This user (中文 Windows) forbids installing anything to C:. Default to `D:\<AppName>\`.
- **Partial file locks**: Kill dead curl processes first: `powershell.exe 'Get-Process | Where-Object { $_.ProcessName -match "curl" } | Stop-Process -Force'`
- **SmartScreen warning**: Portable exes from GitHub are not code-signed. Tell user to click "More info" → "Run anyway".
- **Chinese paths in PowerShell**: Always write `.ps1` files with `utf-8-sig` encoding and execute via `-File`.

## Quick Reference Table

| Action | gh | git + curl |
|--------|-----|-----------|
| Clone | `gh repo clone o/r` | `git clone https://github.com/o/r.git` |
| Create repo | `gh repo create name --public` | `curl POST /user/repos` |
| Fork | `gh repo fork o/r --clone` | `curl POST /repos/o/r/forks` + `git clone` |
| Repo info | `gh repo view o/r` | `curl GET /repos/o/r` |
| Edit settings | `gh repo edit --...` | `curl PATCH /repos/o/r` |
| Create release | `gh release create v1.0` | `curl POST /repos/o/r/releases` |
| List workflows | `gh workflow list` | `curl GET /repos/o/r/actions/workflows` |
| Rerun CI | `gh run rerun ID` | `curl POST /repos/o/r/actions/runs/ID/rerun` |
| Set secret | `gh secret set KEY` | `curl PUT /repos/o/r/actions/secrets/KEY` (+ encryption) |

---

## 12. GitHub Authentication (absorbed from `github-auth`)

### Detection Flow

```bash
# Check what's available
git --version
gh --version 2>/dev/null || echo "gh not installed"
gh auth status 2>/dev/null || echo "gh not authenticated"
git config --global credential.helper 2>/dev/null || echo "no git credential helper"
```

**Decision tree:**
1. `gh auth status` shows authenticated → use `gh` for everything
2. `gh` installed but not authenticated → `gh auth login`
3. No `gh` → use git-only HTTPS with personal access token or SSH

### HTTPS with Token (No gh)

```bash
git config --global credential.helper store
# Then do a git operation and enter the token as password

# Or embed in remote URL:
git remote set-url origin https://<username>:<token>@github.com/<owner>/<repo>.git

git config --global user.name "Their Name"
git config --global user.email "their-email@example.com"
```

### SSH Key

```bash
ssh-keygen -t ed25519 -C "email@example.com" -f ~/.ssh/id_ed25519 -N ""
cat ~/.ssh/id_ed25519.pub  # Add this to GitHub Settings → SSH keys
ssh -T git@github.com      # Verify
git config --global url."git@github.com:".insteadOf "https://github.com/"
```

### gh CLI Auth

```bash
gh auth login                          # Interactive browser login
echo "token" | gh auth login --with-token  # Headless
gh auth setup-git                      # Set up git creds via gh
```

### API Token Without gh

```bash
export GITHUB_TOKEN="<token>"
curl -s -H "Authorization: token $GITHUB_TOKEN" https://api.github.com/user
```

See `scripts/gh-env.sh` for the full auth detection helper.

### Troubleshooting

| Problem | Solution |
|---------|----------|
| `git push` asks for password | Use personal access token or SSH |
| `remote: Permission denied` | Token may lack `repo` scope |
| `ssh: connect timed out` | Try SSH over HTTPS: edit `~/.ssh/config` |
| Multiple accounts | SSH keys per host alias in `~/.ssh/config` |

---

## 13. Issues (absorbed from `github-issues`)

### Viewing Issues

```bash
gh issue list
gh issue list --state open --label "bug"
gh issue view 42
```

With curl: `GET /repos/{owner}/{repo}/issues` with `Authorization: token $GITHUB_TOKEN`.

### Creating Issues

```bash
gh issue create --title "Bug: ..." --body "## Description ..." --label "bug" --assignee "user"
```

Curl: `POST /repos/{owner}/{repo}/issues` with title, body, labels, assignees JSON.

### Managing Issues

| Action | gh | curl |
|--------|-----|------|
| Add labels | `gh issue edit N --add-label "bug"` | `POST /repos/{o}/{r}/issues/N/labels` |
| Assign | `gh issue edit N --add-assignee user` | `POST /repos/{o}/{r}/issues/N/assignees` |
| Comment | `gh issue comment N --body "..."` | `POST /repos/{o}/{r}/issues/N/comments` |
| Close | `gh issue close N` | `PATCH /repos/{o}/{r}/issues/N` — `{"state":"closed"}` |
| Reopen | `gh issue reopen 42` | `PATCH ...` — `{"state":"open"}` |

### Issue Templates

See `templates/bug-report.md` and `templates/feature-request.md` for full templates.

### Triage Workflow

1. List untriaged: `gh issue list --label "needs-triage"`
2. Read and categorize each issue
3. Apply labels and priority
4. Assign if clear
5. Comment with triage notes

---

## 14. Code Review (absorbed from `github-code-review`)

### Local Pre-Push Review

```bash
git diff main...HEAD --stat      # Scope
git diff main...HEAD              # Full diff
git diff main...HEAD -- src/file.py  # Per-file
git diff main...HEAD | grep -n "print(\|TODO\|FIXME"  # Common issues
```

### Review Checklist

- **Correctness**: Edge cases, error paths, does it do what it claims?
- **Security**: No hardcoded secrets, SQL injection, XSS, path traversal
- **Quality**: Clear naming, DRY, single responsibility
- **Testing**: New code paths tested?
- **Performance**: No N+1 queries, blocking in async paths

### GitHub PR Review

```bash
gh pr view 123
gh pr diff 123
gh pr checkout 123                          # Local checkout
gh pr review 123 --approve --body "LGTM"    # Approve
gh pr review 123 --request-changes --body "..." # Request changes
```

With curl: `POST /repos/{o}/{r}/pulls/{n}/reviews` with commit_id, event, body, and comments array for inline comments.

### Review Output Format

```
## Code Review Summary
### Critical
- file:line — issue, suggestion
### Warnings
- file:line — issue
### Suggestions
- file:line — minor improvement
### Looks Good
- positive observations
```

---

## 15. Pull Request Workflow (absorbed from `github-pr-workflow`)

### Branch Creation

```bash
git fetch origin
git checkout main && git pull origin main
git checkout -b feat/description
```

Naming: `feat/`, `fix/`, `refactor/`, `docs/`, `ci/` prefixes.

### Making Commits

```bash
git add src/auth.py tests/test_auth.py
git commit -m "feat: add JWT authentication

- Login/register endpoints
- Auth middleware"
```

Types: `feat`, `fix`, `refactor`, `docs`, `test`, `ci`, `chore`, `perf`.

### Pushing and Creating PR

```bash
git push -u origin HEAD
gh pr create --title "feat: ..." --body "## Summary..." --label "enhancement"
```

With curl: `POST /repos/{o}/{r}/pulls` with head, base, title, body.

### Monitoring CI

```bash
gh pr checks            # One-shot
gh pr checks --watch    # Poll until done
gh run list --branch $(git branch --show-current) --limit 5
gh run view <RUN_ID> --log-failed
```

### Auto-Fix CI Loop

1. Check CI status → identify failures
2. Read failure logs
3. Fix code, commit, push
4. Wait for re-check
5. Repeat up to 3 attempts, then ask user

### Merging

```bash
gh pr merge --squash --delete-branch
gh pr merge --auto --squash --delete-branch  # Auto-merge when CI passes
```

With curl: `PUT /repos/{o}/{r}/pulls/{n}/merge` with `merge_method: "squash"`.

### Workflow Reference

| Stage | Action |
|-------|--------|
| Branch | `git checkout -b fix/desc` then code changes |
| Commit | `git add -A && git commit -m "fix: desc"` |
| Push | `git push -u origin HEAD` |
| PR | `gh pr create --title "fix: desc"` |
| CI | `gh pr checks --watch` |
| Merge | `gh pr merge --squash --delete-branch` |
