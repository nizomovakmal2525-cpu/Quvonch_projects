Quvonch Studio - Windows 10/11
1. Install Python 3 (python.org, py launcher and Tk) and GitHub CLI (cli.github.com).
2. Extract this ZIP. Double-click Boshlash.cmd. Sign in to GitHub if prompted.
3. Select the new Google OAuth Desktop app JSON from Downloads.
4. Select the correct YouTube channel in Google. Review the video upload permission.
5. Only confirm if the target is nizomovakmal2525-cpu/Quvonch_projects.
The tool refreshes the Google token and sends it with the client credentials
to GitHub Actions as one secret, YOUTUBE_OAUTH_JSON. It uploads no video.
Never share the JSON, tokens, device codes or browser callback address.
To disconnect, revoke Quvonch Studio at https://myaccount.google.com/permissions
and delete YOUTUBE_OAUTH_JSON from the repository's Actions secrets.
