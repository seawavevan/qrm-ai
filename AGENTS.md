# Course website maintenance

- This is the existing GitHub Pages project `seawavevan/qrm-ai`. Keep buildless static HTML and relative URLs compatible with `/qrm-ai/`.
- Only publish materials the instructor has explicitly supplied/approved for this website. Never search for and publish other Library files by inference.
- Preserve the original instructor deck outside this public repository. Student copies must exclude instructor notes, missing presenter-window links, and answers explicitly marked for later release.
- Never claim that hiding download controls prevents saving public HTML or files. Do not implement right-click blocking or password checks in client-side JavaScript as security.
- The instructor decides download availability separately for each code file, dataset and replication package. `content/resources.json` supports separate `onlineView`, `allowDownload`, and optional `downloadUrl` fields. These fields control UI links, not access security.
- Do not invent semester schedules, grades, lessons, deadlines or instructor biography. List available lessons only.
- Keep formulas, fonts and runtime assets local where practical. Verify embed, fragment navigation, section/page jumps, standalone opening, fullscreen, mobile layout, and absence of broken local links after functional changes.
- Update both source builders and generated pages. Deploy from `main` root. Do not change hosting providers or repository visibility without the instructor's request.

## HTML deck intake

### Phase 1 — local conversion and verification

- Record the starting commit and working tree status. Keep the approved original unchanged outside the repository, including all branches and temporary staging areas. Work in a clean local checkout. For maintenance-only changes, skip conversion and page generation entirely.
- For large files, inspect counts, selectors, IDs, paths, sizes and hashes locally. Never paste complete HTML, Base64, secrets, or large diffs into chat or logs. Use scoped summaries such as `git diff --stat`.
- Inspect each template before choosing or adapting a chapter-specific converter. Preserve slide order, IDs, text, layout, SVG, formulas, fonts, images, fragments and navigation except for deliberate student-edition exclusions. Compress only when needed, prefer lossless changes, and compare rendering against the original. Never recompress existing decks as routine maintenance.
- Generate the student deck and ordered index together. Wire new lessons into the page builder and navigation. Keep the iframe contract in `assets/site.js` (window.deck next/prev/go/count/index/ids and document deckchange with index, id, previousDisabled and nextDisabled). Inline and shared drivers are both supported.
- Run the chapter converter, then `python3 scripts/build_pages.py`, then `python3 scripts/validate_deck.py --all`. Review warnings and inspect student content manually. Test in a browser as described in README.md. A failed check or broken browser behavior blocks deployment. Never weaken checks or edit published teaching material just to pass.
- If conversion or verification fails, stop, isolate partial outputs and recover only this attempt's generated files from the known good baseline. Preserve unrelated edits. Fix the converter or builder and repeat phase 1 from the original.

### Phase 2 — publish and verify

- After phase 1 passes, review the file list and size changes, stage only approved files, commit and publish through GitHub Pages on main. Verify the deployment status and repeat smoke tests under /qrm-ai/.
- If deployment fails, stop further releases and check the failing commit, Pages logs and paths. If a broken release is live, revert only that release with a new commit and verify recovery. Never force-push or overwrite unrelated changes. Revalidate the fix locally before retrying.
