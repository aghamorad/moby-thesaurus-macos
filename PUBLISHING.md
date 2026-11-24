# Publishing a standalone GitHub repository and release

Suggested public repository: `aghamorad/moby-thesaurus-macos` (you must create it in your own account first; do not use any existing unrelated repository).

1. Sign in to GitHub and create an **empty** public repository named `moby-thesaurus-macos` (do not initialize with a README, .gitignore or license: this folder already has them).
2. Extract the project ZIP on a Mac, open Terminal in the extracted `moby-thesaurus-macos` folder and run:

   ```bash
   git init
   git branch -M main
   git add .
   git commit -m "Initial Moby Thesaurus II macOS Dictionary build"
   git remote add origin https://github.com/aghamorad/moby-thesaurus-macos.git
   git push -u origin main
   ```

   If GitHub asks to authenticate, follow the recommended browser login or Git credential flow (not your account password).
3. On GitHub open the **Actions** tab, select **Build native Apple Dictionary**, and click **Run workflow** on `main` to make sure the macOS runner actually compiles a real `.dictionary`. It will upload a CI artifact even without a release tag.
4. Inspect the build logs and the artifact. If successful, create and push a version tag:

   ```bash
   git tag v1.0.0
   git push origin v1.0.0
   ```

5. The tag triggers the same Mac build, binary ZIP validation and SHA-256 verification. **Only if the build succeeds** does the workflow create a GitHub release with the detailed `RELEASE_NOTES.md` body and attach the `.dictionary.zip` and checksums. Verify the Releases page and test the extracted bundle in Dictionary.app.

## If you already have a GitHub repository

Instead of creating a new one, ask the maintainer to push these source files into the *intended* new repository. Do not overwrite an existing repository whose project is unrelated.

## Release expectations

The `.github/workflows/build.yml` is a proposed pipeline. The converter has been unit-tested on Linux, but actual Mac compilation and interactive Dictionary.app behavior must be verified. GitHub-hosted macOS runners may reject outdated DDK binaries; if so, use a newer official DDK and review the build logs before publishing.
