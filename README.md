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

## Usage

```bash
python reposnap.py <source_repo_url> <destination_repo_url>
```

### Example

```bash
python reposnap.py https://github.com/user/source-repo.git https://github.com/user/destination-repo.git
```

The destination repository must already exist on GitHub (or your git host). RepoSnap doesn't create new repositories—it pushes to existing ones.

## How it works

1. Creates a temporary `reposnap` folder in the current directory
2. Clones the source repository into it
3. Removes all git history (`.git` folder)
4. Initializes a fresh git repository
5. Adds all files and creates an initial commit
6. Sets the destination as the remote origin
7. Pushes everything to the destination
8. Cleans up the temporary folder

## Logging

A `logs.txt` file is created during execution with detailed information about each step. If everything succeeds, the log file is automatically deleted. If an error occurs, check `logs.txt` for details.

## Requirements

- Python 3.6+
- Git
- Read/write access to both source and destination repositories
- Destination repository must already exist

## Notes

- The script uses a progress bar to show what's happening
- Only source and destination URLs are displayed—everything else is logged
- Works on Windows, macOS, and Linux
- The destination `main` branch will be force-updated with the new content

## Troubleshooting

If something goes wrong:

1. Check `logs.txt` for detailed error messages
2. Make sure you have git installed and configured
3. Verify that the destination repository exists and you have push access
4. Ensure the source repository URL is correct and accessible

## License

MIT © Arpan Mandal
