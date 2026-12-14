# Add this package to the already-existing GitHub repository

Repository: `mervecevik-sudo/MerveCevik_dsa210_project` (currently public). **Do not create another repo or rename this one.**

## GitHub Desktop — recommended
1. Install/open GitHub Desktop and sign in to your GitHub account.
2. Choose **File → Clone Repository** and select your existing `MerveCevik_dsa210_project`.
3. Unzip the provided package. Copy the **contents inside** `DSA210_GitHub_Ready` (not that folder as an extra nesting level) into the cloned repository folder. Accept replacing the placeholder README.
4. Verify that the cloned repository root contains `README.md`, `.gitignore`, `AGENTS.md`, `requirements.txt`, `scripts/`, `tests/`, `docs/`.
5. In GitHub Desktop **Changes**, review each file. There should be **no CSV, raw chats, XML, PDF medical reports, HTML Instagram archives, or personal data**. Do not stage private figures or datasets.
6. Commit: `Set up privacy-safe DSA210 research repository`. Then click **Push origin**.
7. Open the GitHub URL to verify the README, code and docs render correctly.

## Notes
- This package intentionally includes no real raw data or private daily tables, and no personal plot images.
- Do not upload the ZIP file directly into GitHub: GitHub will store it as a ZIP, not unpack it.
- `.gitignore` cannot protect information that was committed previously. Check commit history if you accidentally pushed anything private.
- Repo must be public for evaluation, but you can make it private while developing if desired. Preserve the stable repo name and regular commit history.
