---
name: instagram-follow-audit
description: Find the Instagram accounts a user follows that do not follow them back. Request official Meta exports for one or more of the user's profiles, download the ZIPs, and produce a separate CSV for each account.
---

# Instagram Follow Audit

Use the handles the user supplied in this conversation. Preserve punctuation, especially dots and underscores. This skill reports **following minus followers** at export time. A question about who unfollowed since an earlier date needs follower snapshots from both dates. Leave all follow relationships untouched.

## Get an official export

1. Record the local date, time zone, and target handles. Track each account's request, status, expected file count, and saved paths separately. When resuming after authentication or a download, continue from the existing request. If the user supplies the ZIPs for this run, start at the comparison.
2. Use the available Computer Use tool to open Instagram in the user's signed-in browser. Check the active profile link. To change profiles, use **More → Switch accounts**. An old Accounts Center tab may still show the previous account. After switching, refresh and check the exact Instagram handle again in the export dialog.
3. Open [Meta Accounts Center's export page](https://accountscenter.instagram.com/info_and_permissions/dyi/). Choose **Create export → target Instagram profile → Export to device**. Under information selection, clear the default selections in every category and select only **Followers and following**. Choose **All time** and **JSON**. Check the profile and all three settings before starting. The labels may vary by language. For multiple accounts, submit their requests before waiting where practical.
4. Check the account's current activity. **Requested** means Meta accepted the request and is preparing it. Check back at intervals, refreshing under the correct account. Resume an existing matching request when retrying. For sign-in or reauthentication, hand off the browser to the user when supported and let them enter their credentials directly on Meta. Keep passwords and verification codes out of chat and files. After control returns, inspect the current screen before continuing.
5. At **Available to download**, open the download list and click **Download** for every file belonging to that account's request. Complete the browser's save dialog and verify the actual ZIP paths on disk. A status change or a button click alone does not prove the download succeeded. Work on other available accounts during a wait and report each verified result as it becomes ready.
6. Match each ZIP to the account and request you observed. The service date in the filename can differ by one day from the user's local date. Use the verified export date, not an older file that happens to be in Downloads. For a user-supplied historical export, label the result with its historical date. Avoid treating a partially visible or scrolled profile list as a complete export.

## Compare and deliver

Run the helper **relative to this installed skill's directory**, once per account. Supply the verified export date in the user's time zone. If Meta split the export, include every ZIP from that request.

```sh
python3 scripts/compare.py their_handle "/path/to/instagram-their_handle-YYYY-MM-DD-id.zip" --as-of YYYY-MM-DD
```

The command emits JSON containing account counts and the CSV path. Use `--output-dir` for an alternate local destination. Give the user each account's export date, followers, following, mutuals, count of accounts that don't follow back, and a link to the complete CSV. A count of zero is a valid result. If any account is still pending or a file is missing, state its actual status. When the profile and the export display different totals, identify the export as the source of the report.
