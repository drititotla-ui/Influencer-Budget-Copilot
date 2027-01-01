# Contributing to Influencer Budget Co-pilot

Thank you for building **Influencer Budget Co-pilot** collaboratively. To preserve clean integration, reliable testing, and accurate GitHub contribution attribution before our **January 4, 2027** deadline, both contributors follow the workflow below.

## Team Roles & Ownership

| Contributor | GitHub | Role & Area of Ownership |
|---|---|---|
| Driti Totla | `@drititotla-ui` | Repository owner, Frontend & Integration Lead, **final reviewer & designated sole merger to `main`** |
| Pritika | `@mailtopritika-ux` | ML & Backend Lead (dataset validation/docs, EDA, preprocessing, ML, recommendations, optimization, staged investment, tracking/reallocation, backend tests) |

Each developer retains authorship and GitHub contribution attribution for their own commits and pull requests.

## Branch & PR Workflow

1. **Always branch from the latest `main`:**
   ```bash
   git checkout main
   git pull origin main
   git checkout -b <type>/<issue-number>-<short-slug>
   ```
   Examples: `feat/4-validate-dataset`, `feat/14-campaign-form`, `fix/41-budget-edge-case`, `docs/5-dataset-dictionary`.
2. **One issue per branch / PR:** Keep PRs small, focused, and independently reviewable.
3. **Preserve authorship:** Commit using your own GitHub-linked email (`git config user.name` and `git config user.email`). Do **not** commit or rewrite another contributor's work under your identity.
4. **Open a Pull Request targeting `main`:**
   - Fill out `.github/PULL_REQUEST_TEMPLATE.md`.
   - Link the issue using `Closes #<issue-number>`.
   - Attach test output (`pytest`) or screenshots for UI changes.
5. **Cross-review:** Both developers may review and comment on each other's PRs.
6. **Final merge gate:**
   - Every PR requires **review, testing, and approval by `@drititotla-ui`** before merging.
   - **Auto-merge is disabled.**
   - **`@mailtopritika-ux` must NOT merge PRs into `main`.** `@drititotla-ui` is the sole merger.
   - Use **Create a merge commit** (or preserve-author commits) so individual commit attribution remains intact.

## Project Constraints

- **Stack:** Python, Streamlit, Pandas, NumPy, scikit-learn, SciPy, Plotly.
- **Core workflow:** Campaign input → ML predictions → Influencer recommendations → Budget optimization → Evidence-based staged investment → Performance evaluation → Budget reallocation.
- **Existing dataset:** `data/influencers.csv` is already generated (Pritika submits it via PR; do not regenerate).
- **Honest disclosure:** Always label synthetic dataset records, model estimates, and simulated campaign results honestly in docs, code outputs, and UI.
- **Budget safety:** Never exceed available or remaining campaign funds.
- **Out of scope:** No Instagram scraping/API, authentication, payments, mobile apps, or chatbot.

## Branch Protection & Personal-Repo Enforcement Limitations

Repository settings enforce:
- Pull request required before merging into `main` (blocks direct pushes).
- Force pushes and branch deletions disabled.
- Stale review dismissal enabled.
- Code Owner review (`@drititotla-ui` via `.github/CODEOWNERS`) enabled.
- Repository auto-merge disabled.

> **GitHub personal-repository limitation:** Because `drititotla-ui/Influencer-Budget-Copilot` is owned by a personal GitHub account (not an Organization), GitHub Free does **not** expose per-user "Restrict who can push/merge to matching branches" rules.
>
> - **Technically enforced by GitHub:** No direct pushes to `main`, no force pushes, no branch deletions, PR + Code Owner review required, and no auto-merge.
> - **Enforced by policy:** Once `@drititotla-ui` approves a PR, a collaborator with `write` access technically *could* click Merge — `@mailtopritika-ux` must leave the final merge strictly to `@drititotla-ui`.
> - For `@drititotla-ui`'s own PRs, GitHub prevents self-approval; `@drititotla-ui` still completes testing/self-review (and invites `@mailtopritika-ux` review when touching shared interfaces) before merging using admin override.
