# Yifan Cui · Academic homepage

[Homepage](https://efan-cui.github.io/) · [TangentQuant](https://efan-cui.github.io/TangentQuant/)

## Update the site

The homepage publishes from `main`. The project page lives on the `gh-pages` branch of `Efan-Cui/TangentQuant`. On the research server, its worktree is `../TangentQuant-project`.

- Edit `site-data/academic.json` for publications, resource URLs and education. Keep author order and use `Family, Given` for each name. Use a stable lowercase ID. Blank `video` and `slides` keep the project controls disabled and omit the corresponding homepage links. After uploading a resource, set its public URL once here.
- Edit `profile-data.js` for news, patents, experience, other projects, awards and academic profiles. Use only public information. Empty sections stay hidden.
- Edit the introduction directly in `index.html`. The generator owns only the marked blocks and the version parameters on local stylesheets and scripts.

From the homepage directory, run the following with Python 3.10 or newer. Substitute the project worktree path if needed.

```bash
python3 tools/build.py --project ../TangentQuant-project
python3 tools/build.py --check --project ../TangentQuant-project
python3 tools/check_links.py --project ../TangentQuant-project --online
```

The build writes static HTML, citation files and the sitemap. It updates the bilingual footer date in Beijing time on a content change and preserves it on a no-op rebuild. Without `--project`, only the homepage is built. Review the diffs and publish changed files in both worktrees, project first. The build never pushes commits.

Use `--deployed` with the link checker to test the published assets. Rate limits, temporary server errors and denied automated requests are reported separately from broken links. The read-only check workflow runs on main pushes, on Mondays and on demand.

## Graphics

Existing assets are checked in. To rebuild social cards, favicons and responsive previews after a visual change, run `python3 tools/render_assets.py --project ../TangentQuant-project` with Python Playwright and Google Chrome, then rebuild the site. The full-resolution figures remain on the project page. Lato web fonts are served locally under the [SIL Open Font License](fonts/OFL.txt).

## Credits

The original layout follows the [academic homepage template](https://w-r-s.github.io/academic-homepage-template/).

This homepage benefits from many projects and tools, including but not limited to:

- Claude Code with Opus 4.6
- CodeX with GPT-5.5
- Audio-Interaction: https://xzf-thu.github.io/Audio-Interaction/

> Keep the layout, customize the content, and make it yours.
