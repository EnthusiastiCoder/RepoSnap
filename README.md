# RepoSnap

A lightweight CLI tool to mirror repository contents from one git repository to another without keeping the commit history.

## What it does

RepoSnap clones a source repository and pushes its current state (files only) to a destination repository. The destination gets a single initial commit with all the files, completely discarding the source repository's history.

This is useful when you want to:
- Copy code from one repo to another without historical baggage
- Create a clean slate for a forked project
- Migrate code between different version control systems
- Archive the latest state of a project without past commits

## Installation

Make sure you have Python 3.6+ and git installed.

```bash
pip install tqdm
```

If you plan to use the auto-create feature, install GitHub CLI:

```bash
# macOS
brew install gh

# Windows (with Scoop)
scoop install gh

# Or download from https://github.com/cli/cli
```

Then log in to GitHub:

```bash
gh auth login
```

This is a one-time setup—just follow the prompts and you're good to go. The process is simple and seamless.

## Usage

```bash
python reposnap.py <source_repo_url> <destination_repo_url_or_name>
```

The destination argument can be either:
- A full GitHub URL (if repository already exists)
- A repository name (the tool will create it)

### Using existing destination repository

```bash
python reposnap.py https://github.com/user/source-repo.git https://github.com/user/destination-repo.git
```

### Creating a new destination repository

If you pass just a repository name, RepoSnap will create the repository using GitHub CLI:

```bash
python reposnap.py https://github.com/user/source-repo.git my-new-repo
```

The new repository will be created as a public repository on your GitHub account. This requires `gh` (GitHub CLI) to be installed and configured.

## How it works

1. Creates a temporary `reposnap` folder in the current directory
2. If destination is a repo name: creates a new public GitHub repository with that name
3. Clones the source repository into the temporary folder
4. Removes all git history (`.git` folder)
5. Initializes a fresh git repository
6. Adds all files and creates an initial commit
7. Sets the destination as the remote origin
8. Pushes everything to the destination
9. Cleans up the temporary folder

## Logging

A `logs.txt` file is created during execution with detailed information about each step. If everything succeeds, the log file is automatically deleted. If an error occurs, check `logs.txt` for details.

## Requirements

- Python 3.6+
- Git
- `gh` (GitHub CLI) - only needed if you want to auto-create repositories
- Read/write access to both source and destination repositories

## Notes

- The script uses a progress bar to show what's happening
- Only source and destination are displayed—all other operations are logged
- Works on Windows, macOS, and Linux
- When using a repo name, the tool creates a new public repository on your GitHub account
- The destination `main` branch will be overwritten with the new content
- Either a destination URL or name is mandatory—you must provide one

## Troubleshooting

If something goes wrong:

1. Check `logs.txt` for detailed error messages
2. Make sure you have git installed and configured
3. Verify that the destination repository exists and you have push access
4. Ensure the source repository URL is correct and accessible

## License

MIT © Arpan Mandal
