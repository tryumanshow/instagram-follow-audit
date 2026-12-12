# Instagram Follow Audit

Find the Instagram accounts you follow that don’t follow you back. Ask your agent once and get a CSV for each of your accounts.

![A tuxedo cat asks a question at a laptop, downloads a ZIP, and checks the resulting CSV.](assets/workflow.webp)

Some people follow you, wait for the follow-back, then quietly unfollow. A little cheeky. Sometimes it’s someone you’ve known for years. Maybe you drifted apart. Maybe things got awkward. If all you want to know is *“Am I still following them?”* and *“Do they follow me back?”*, you can skip the scrolling.

## Quick start

You’ll need Git, Bash, Python 3.9 or newer, and an agent that can operate your browser and access its downloads. The browser workflow has been exercised with Codex and Chrome on macOS. The Python comparison uses only the standard library.

```sh
git clone https://github.com/tryumanshow/instagram-follow-audit.git
cd instagram-follow-audit
./install.sh codex
```

Start a new Codex chat with Computer Use available and ask for one or more of **your own** accounts. Replace the example handles with yours.

```text
$instagram-follow-audit Check @your_handle and @your_art_account today.
Download the exports and give me a separate CSV of everyone who doesn’t follow each account back.
```

The installer also accepts `claude` for Claude Code. The browser steps require a compatible computer-use tool in that session. If you already have the ZIP, you can run the [offline comparison](#already-have-the-zip) with Python alone.

## What happens when you run it?

1. **Choose the account.** The agent opens Instagram in your browser, switches profiles if needed, and checks the exact handle in Meta Accounts Center. Dots and underscores count.
2. **Request the export.** It selects **Export to device → Followers and following → All time → JSON**. “All time” includes older follow relationships that a shorter date range could miss.
3. **Wait and download.** Meta first marks the request as *Requested*. The agent checks back while the session is running. Once the export is *Available to download*, it opens the file list, downloads every part from that request, and confirms the ZIPs reached your device.
4. **Compare and save.** The Python helper reads the follower and following entries, normalizes and deduplicates the usernames, then writes each account in **following minus followers** to a CSV. The agent returns the totals and a link to the file.

For multiple accounts, the agent keeps each export separate. If you pause for authentication, you can resume in the same chat.

## What the report tells you

Suppose you follow five accounts and three follow you back. Your CSV contains the other two, one per row. These example handles are invented. [View the sample CSV](examples/sample-report.csv)

| username | profile_url |
| --- | --- |
| audit_demo_inkfox | https://www.instagram.com/audit_demo_inkfox/ |
| audit_demo_moonfern | https://www.instagram.com/audit_demo_moonfern/ |

The report describes the relationships in **one export**. To answer *“Who stopped following me since last month?”*, you’d need follower lists from both dates. A single export can’t tell you whether someone ever followed you or why they left.

## Sign-in and privacy

In a normal run, the only time you need to step in is when Instagram or Meta asks you to sign in, confirm your identity, or re-enter your password to download a file. Enter credentials directly in the browser. The skill does not ask you to paste them into chat. Browser or device permission prompts may also need your input.

The comparison script reads the ZIP locally and makes no network requests. It does not follow or unfollow accounts. The ZIP and CSV contain usernames and stay in the destination you choose. Your agent provider’s usual data settings still apply to browser content and any results shown in chat.

## Already have the ZIP?

Keep the original Meta filename. Replace the example path and date below with the file you downloaded and the local date of that export. For a split export, pass all its ZIP paths after the handle.

```sh
python3 instagram-follow-audit/scripts/compare.py your_handle \
  "$HOME/Downloads/instagram-your_handle-2026-04-18-example.zip" \
  --as-of 2026-04-18
```

The command prints the follower, following, mutual, and non-reciprocal counts plus the CSV path. The CSV goes next to the first ZIP by default. Use `--output-dir PATH` to choose another directory. If a later export on the same day gives a different answer, the helper adds a numeric suffix and preserves the earlier report.

## How it’s put together

| File | Job |
| --- | --- |
| [SKILL.md](instagram-follow-audit/SKILL.md) | Guides the agent through profile selection, export settings, authentication handoff, download, and reporting. |
| [compare.py](instagram-follow-audit/scripts/compare.py) | Reads the official JSON files inside the ZIP and writes the CSV. Also works without an agent. |
| [test_compare.py](tests/test_compare.py) | Tests split exports, duplicate handles, zero matches, and mismatched inputs using synthetic data. |

Run the tests with `python3 -m unittest discover -s tests`. To update an installed copy, run `./update.sh codex` from this clone. To remove it, run `./uninstall.sh codex`. Your downloaded exports and reports are preserved.
