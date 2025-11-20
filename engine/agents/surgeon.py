import os
from git import Repo

class Surgeon:
    """
    Surgeon agent responsible for applying fixes to the codebase.
    """
    def apply_fix(self, plan, repo_path):
        """
        Applies the fix specified in the plan to the given file.

        Args:
            plan (dict): The repair plan containing the fix.
            repo_path (str): The path to the codebase.

        Returns:
            tuple: (success (bool), message (str))
        """
        target_file = plan.get('target_file')
        code_to_replace = plan.get('code_to_replace')
        replacement_code = plan.get('replacement_code')

        if not target_file or code_to_replace is None or replacement_code is None:
             return False, "Invalid plan: Missing required fields."

        # Step 1: Locate
        full_path = os.path.join(repo_path, target_file)
        
        if not os.path.exists(full_path):
             return False, f"Target file not found: {full_path}"

        try:
            # Step 2: Read
            with open(full_path, 'r', encoding='utf-8') as f:
                file_content = f.read()

            # Step 3: Verify
            if code_to_replace not in file_content:
                return False, "Code block not found in file. Analyst hallucinated."

            # Step 4: Patch
            # Only replace the first occurrence to be safe, or all? 
            # Usually precise replacement is better. Let's assume one occurrence or replace all if identical.
            # Given the prompt asked for "Exact string to find", replace should work.
            new_content = file_content.replace(code_to_replace, replacement_code)

            # Step 5: Write
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(new_content)

            return True, "File patched successfully"

        except Exception as e:
            return False, f"Failed to apply fix: {e}"

    def create_pull_request(self, repo_path: str, run_id: str):
        """
        Creates a pull request with the AI-generated fixes.

        Args:
            repo_path (str): The path to the git repository.
            run_id (str): The unique run ID for branch naming.

        Returns:
            dict: {"success": bool, "message": str, "branch": str, "error": str}
        """
        try:
            # 1. Token Check
            github_token = os.environ.get("GITHUB_TOKEN")
            if not github_token:
                return {"success": False, "error": "GITHUB_TOKEN not found in environment variables"}

            repo = Repo(repo_path)
            
            # Check for changes (dirty or untracked)
            if not repo.is_dirty() and not repo.untracked_files:
                return {"success": False, "error": "No changes to commit"}

            # 2. Unique Branch
            branch_name = f"fix/resurrect-{run_id[:8]}"
            print(f"Creating branch: {branch_name}")
            
            # Create and checkout
            new_branch = repo.create_head(branch_name)
            new_branch.checkout()

            # 3. Commit
            print("Staging and committing changes...")
            repo.git.add(A=True) # Add all files
            repo.index.commit(f"fix: auto-repair by Resurrect AI (Run {run_id[:8]})")

            # 4. Authenticated Push
            if not repo.remotes:
                return {"success": False, "error": "No remote repository configured"}

            origin = repo.remotes.origin
            origin_url = origin.url
            
            # Inject Token into URL
            if origin_url.startswith("https://"):
                auth_url = origin_url.replace("https://", f"https://{github_token}@")
            elif origin_url.startswith("git@github.com:"):
                # Convert SSH to HTTPS with token
                repo_part = origin_url.replace("git@github.com:", "").replace(".git", "")
                auth_url = f"https://{github_token}@github.com/{repo_part}.git"
            else:
                # Fallback or other protocol
                auth_url = origin_url

            print(f"Pushing branch {branch_name} to remote...")
            # Use git push directly with the authenticated URL
            repo.git.push(auth_url, branch_name)

            return {
                "success": True,
                "message": f"Successfully pushed branch '{branch_name}' to remote",
                "branch": branch_name
            }

        except Exception as e:
            print(f"[ERROR] Push failed: {e}")
            return {
                "success": False,
                "error": str(e)
            }
