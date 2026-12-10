# Publish on GitHub — Windows

1. Review the MIT license and every file. This is a public-release candidate; public copies and forks cannot reliably be withdrawn. Never extract into or publish the private Cortex AI root.
2. Extract the ZIP into a new empty folder, e.g. `C:\Cortex AI\OpenSource\RCM_V1.0`. Enter the `cortex-rcm` subfolder containing README.md.
3. Install Python 3.11+ from https://www.python.org/downloads/ if missing, and GitHub CLI from https://cli.github.com/ and Git from https://git-scm.com/download/win if missing. Open a new PowerShell window after installation.
4. Run the local tests from the project root: `py -3 -m unittest discover -s tests -v`. Follow the README demo commands using `py -3` if needed. No pip upgrade or dependencies are necessary for this source-mode test.
5. Sign in using `gh auth login` (GitHub.com, HTTPS, browser login, authorize Git if asked), then `gh auth status`.
6. In the project root only, run `git init -b main`, `git add .`, `git status --short`, and `git diff --cached --stat`. Inspect `git diff --cached` for private content. If Git requires author details, configure `git config user.name "YOUR NAME"` and `git config user.email "YOUR GITHUB NOREPLY EMAIL"` locally in this repo. Then run `git commit -m "Initial Cortex RCM 1.0.0 release"`.
7. Create and push a **private** repository first: `gh repo create cortex-rcm --private --source . --remote origin --push`. If the name already exists, stop rather than overwriting it. Visit `gh repo view --web`. Review all published files and the Actions tab.
8. After explicit review and agreement to MIT licensing, use repository Settings > General > Danger Zone > Change repository visibility > Public. Follow GitHub's confirmation prompts. Do not publish the parent directory, private chat export or Knowledge Vault. Enable private vulnerability reporting in Security settings if available.
9. In Actions, check the Linux and Windows test matrix. Re-run if needed; fix failures before releasing. On the repository page, choose Releases > Draft a new release, create tag `v1.0.0` on main, title `Cortex RCM 1.0.0`, summarize actual features and limitations, then publish. GitHub automatically creates source archives.
10. Maintain the project with genuine issues, fixes and external feedback. Apply for Claude for Open Source at https://claude.com/contact-sales/claude-for-oss if appropriate. A new repo alone does not meet typical published impact criteria; do not fabricate metrics or claim adoption. The program page determines current plan naming and eligibility.

Official GitHub import guide: https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github

Alternative: GitHub Desktop (https://desktop.github.com/), create/add the repository in the extracted project folder, review and commit, publish private, review, then change visibility explicitly.
