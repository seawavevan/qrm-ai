# Course website maintenance

- This is the existing GitHub Pages project `seawavevan/qrm-ai`. Keep buildless static HTML and relative URLs compatible with `/qrm-ai/`.
- Only publish materials the instructor has explicitly supplied/approved for this website. Never search for and publish other Library files by inference.
- Preserve the original instructor deck outside this public repository. Student copies must exclude instructor notes, missing presenter-window links, and answers explicitly marked for later release.
- Never claim that hiding download controls prevents saving public HTML or files. Do not implement right-click blocking or password checks in client-side JavaScript as security.
- The instructor decides download availability separately for each code file, dataset and replication package. `content/resources.json` supports separate `onlineView`, `allowDownload`, and optional `downloadUrl` fields. These fields control UI links, not access security.
- Do not invent semester schedules, grades, lessons, deadlines or instructor biography. List available lessons only.
- Keep formulas, fonts and runtime assets local where practical. Verify embed, fragment navigation, section/page jumps, standalone opening, fullscreen, mobile layout, and absence of broken local links after functional changes.
- Update both source builders and generated pages. Deploy from `main` root. Do not change hosting providers or repository visibility without the instructor's request.
