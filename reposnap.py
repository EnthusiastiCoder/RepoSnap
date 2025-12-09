import subprocess
import sys
import shutil
import os
import stat
from datetime import datetime
from tqdm import tqdm

LOG_FILE = "logs.txt"
script_dir = os.path.dirname(os.path.abspath(__file__))
log_file = os.path.join(script_dir, LOG_FILE)

def log(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")

def handle_remove_readonly(func, path, exc):
    os.chmod(path, stat.S_IWRITE)
    func(path)
    log(f"Removed readonly attribute from: {path}")

def run(cmd, cwd=None):
    log(f"Running command: {cmd} (cwd: {cwd})")
    result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        error_msg = result.stderr.strip() or result.stdout.strip()
        log(f"ERROR: {error_msg}")
        return False
    log(f"SUCCESS: {result.stdout.strip()}")
    return True

def main():
    if len(sys.argv) != 3:
        print("Usage: python reposnap.py <source_repo_url> <destination_repo_url_or_name>")
        sys.exit(1)
    
    if os.path.exists(log_file):
        os.remove(log_file)
    
    source_url = sys.argv[1]
    print("Source URL:", source_url)
    dest_input = sys.argv[2]
    
    log(f"Starting RepoSnap: {source_url} -> {dest_input}")
    
    if dest_input.startswith("https://"):
        dest_url = dest_input
        log("Destination is a URL")
    else:
        log(f"Destination is a repo name, creating repository: {dest_input}")
        create_cmd = f"gh repo create {dest_input} --public"
        result = subprocess.run(create_cmd, shell=True, capture_output=True, text=True)
        if result.returncode != 0:
            error_msg = result.stderr.strip() or result.stdout.strip()
            log(f"ERROR: Failed to create repository: {error_msg}")
            print(f"\n❌ Error creating repository: {error_msg}")
            print("Check logs.txt for more details.")
            sys.exit(1)
        log(f"Repository created successfully")
        dest_url = f"https://github.com/{subprocess.run('gh api user -q .login', shell=True, capture_output=True, text=True).stdout.strip()}/{dest_input}.git"
        log(f"Destination URL: {dest_url}")

    print("Destination URL:", dest_url)
    cwd = os.getcwd()
    reposnap_dir = os.path.join(cwd, "reposnap")
    
    steps = [
        "Preparing workspace",
        "Cloning source repository",
        "Removing git history",
        "Initializing new repository",
        "Setting remote origin",
        "Adding files",
        "Committing changes",
        "Pushing to destination"
    ]
    
    with tqdm(total=len(steps), desc="Progress", unit="step", bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt}') as pbar:
        pbar.set_description("Preparing workspace")
        try:
            if os.path.exists(reposnap_dir):
                log("Removing any existing remote origin...")
                run("git remote remove origin", cwd=reposnap_dir)
            
            if os.path.exists(reposnap_dir):
                log("Removing existing reposnap folder...")
                shutil.rmtree(reposnap_dir, onerror=handle_remove_readonly)
                log("Existing folder removed")
            
            log("Creating reposnap folder...")
            os.makedirs(reposnap_dir)
            log("Folder created")
        except Exception as e:
            log(f"ERROR: Error managing reposnap folder: {e}")
            print(f"\n❌ Failed at: Preparing workspace. Check logs.txt for details.")
            sys.exit(1)
        pbar.update(1)
        
        pbar.set_description("Cloning source repository")
        log(f"Cloning {source_url}...")
        if not run(f"git clone {source_url} .", cwd=reposnap_dir):
            print(f"\n❌ Failed at: Cloning source repository. Check logs.txt for details.")
            sys.exit(1)
        log("Repository cloned")
        pbar.update(1)
        
        pbar.set_description("Removing git history")
        try:
            log("Removing .git directory...")
            git_dir = os.path.join(reposnap_dir, ".git")
            if os.path.exists(git_dir):
                shutil.rmtree(git_dir, onerror=handle_remove_readonly)
            log("Git history removed")
        except Exception as e:
            log(f"ERROR: Error removing .git directory: {e}")
            print(f"\n❌ Failed at: Removing git history. Check logs.txt for details.")
            sys.exit(1)
        pbar.update(1)
        
        pbar.set_description("Initializing new repository")
        log("Initializing new git repository...")
        if not run("git init", cwd=reposnap_dir):
            print(f"\n❌ Failed at: Initializing new repository. Check logs.txt for details.")
            sys.exit(1)
        log("Git initialized")
        pbar.update(1)
        
        pbar.set_description("Setting remote origin")
        log("Removing any existing remote origin...")
        run("git remote remove origin", cwd=reposnap_dir)
        
        log("Setting remote origin...")
        if not run(f"git remote add origin {dest_url}", cwd=reposnap_dir):
            print(f"\n❌ Failed at: Setting remote origin. Check logs.txt for details.")
            sys.exit(1)
        log("Remote origin set")
        pbar.update(1)
        
        pbar.set_description("Adding files")
        log("Adding files...")
        if not run("git add .", cwd=reposnap_dir):
            print(f"\n❌ Failed at: Adding files. Check logs.txt for details.")
            sys.exit(1)
        log("Files added")
        pbar.update(1)
        
        pbar.set_description("Committing changes")
        log("Committing...")
        if not run('git commit -m "Initial Draft"', cwd=reposnap_dir):
            print(f"\n❌ Failed at: Committing changes. Check logs.txt for details.")
            sys.exit(1)
        log("Committed")
        pbar.update(1)
        
        pbar.set_description("Pushing to destination")
        log(f"Pushing to {dest_url}...")
        if not run("git push origin main", cwd=reposnap_dir):
            print(f"\n❌ Failed at: Pushing to destination. Check logs.txt for details.")
            sys.exit(1)
        log("Pushed successfully")
        pbar.update(1)
    
    try:
        log("Cleaning up temporary folder...")
        os.chdir(cwd)
        shutil.rmtree(reposnap_dir, onerror=handle_remove_readonly)
        log("Temporary folder removed")
    except Exception as e:
        log(f"WARNING: Could not remove temporary folder: {e}")
    
    print("\n✅ Done! Repository transferred successfully.")
    log("Repository transferred successfully")
    
    if os.path.exists(log_file):
        os.remove(log_file)

if __name__ == "__main__":
    main()