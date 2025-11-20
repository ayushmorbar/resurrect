import os
import shutil
import uuid
import tempfile
import traceback
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import git

from agents.observer import Observer
from agents.dispatcher import Dispatcher
from agents.config_analyst import ConfigurationAnalyst
from agents.code_architect import CodeArchitect
from agents.surgeon import Surgeon

# Added version print
print("RESURRECT ENGINE loaded - Safe Mode Active")

# Load environment variables
load_dotenv()

app = FastAPI(title="Resurrect Engine API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins (for dev only)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Agent Instances
observer = Observer()
dispatcher = Dispatcher()
config_analyst = ConfigurationAnalyst()
code_architect = CodeArchitect()
surgeon = Surgeon()

@app.on_event("startup")
async def startup_event():
    print("[INFO] Application Startup: Building Docker Sandbox...")
    success = observer.build_image()
    if success:
        print("[INFO] Docker Sandbox Built Successfully")
    else:
        print("[ERROR] Docker Sandbox Build Failed! Agents may not work.")

# Define workspaces directory relative to project root
WORKSPACES_DIR = os.path.join(os.getcwd(), "temp_workspaces")
if not os.path.exists(WORKSPACES_DIR):
    os.makedirs(WORKSPACES_DIR)

class RepoRequest(BaseModel):
    repo_url: str

@app.post("/heal")
async def heal_repo(request: RepoRequest):
    """
    Clones a repo, attempts to fix it, and returns the result.
    """
    # Create a unique directory inside temp_workspaces
    run_id = str(uuid.uuid4())
    repo_path = os.path.join(WORKSPACES_DIR, run_id)
    
    try:
        # Clean the input path (remove file:// prefix if present)
        clean_url = request.repo_url.replace("file:///", "").replace("file://", "")
        
        # Resolve relative paths if it's a local path
        if os.path.exists(clean_url):
            clean_url = os.path.abspath(clean_url)

        if os.path.isdir(clean_url):
            print(f"DEBUG: Detected local path. Copying from {clean_url} to {repo_path}...")
            try:
                shutil.copytree(clean_url, repo_path, ignore=shutil.ignore_patterns('.git', 'node_modules'))
            except Exception as e:
                print(f"[ERROR] Local Copy failed: {e}")
                raise HTTPException(status_code=500, detail=f"Local Copy failed: {e}")
        else:
            print(f"DEBUG: Detected remote URL. Cloning {request.repo_url} to {repo_path}...")
            try:
                git.Repo.clone_from(request.repo_url, repo_path)
            except Exception as e:
                print(f"[ERROR] Git Clone failed: {e}")
                raise HTTPException(status_code=500, detail=f"Git Clone failed: {e}")

        # Debug Directory Structure
        print(f"DEBUG: Cloned into {repo_path}")
        if os.path.exists(repo_path):
            print(f"DEBUG: Contents: {os.listdir(repo_path)}")
        else:
            print("DEBUG: Folder does not exist!")

        # Smarter Validation: Check for package.json
        if not os.path.exists(os.path.join(repo_path, "package.json")):
            # Check subfolders
            contents = os.listdir(repo_path)
            # Filter for directories
            dirs = [d for d in contents if os.path.isdir(os.path.join(repo_path, d)) and not d.startswith('.')]
            
            found_in_subdir = False
            if len(dirs) == 1:
                subdir_path = os.path.join(repo_path, dirs[0])
                if os.path.exists(os.path.join(subdir_path, "package.json")):
                    print(f"DEBUG: Found package.json in subfolder {dirs[0]}. Updating repo_path.")
                    repo_path = subdir_path
                    found_in_subdir = True
            
            if not found_in_subdir:
                raise HTTPException(status_code=500, detail="Clone failed or package.json missing in the cloned repository (checked root and single subfolder).")

        # Path Normalization
        repo_path = os.path.abspath(repo_path)
        print(f"Working with absolute repo path: {repo_path}")

        MAX_RETRIES = 3
        logs_history = []
        files_changed = []
        status = "failed"

        try:
            for attempt in range(1, MAX_RETRIES + 1):
                print(f"Attempt {attempt}/{MAX_RETRIES}")
                
                # Step 1: Observe
                # Use the global observer instance which has the image built
                success, logs = observer.run_test(repo_path)
                logs_history.append(f"Attempt {attempt} Logs:\n{logs}")
                
                if success:
                    status = "fixed" if attempt > 1 else "healthy"
                    break
                
                # Step 2: Analyze & Dispatch
                print("[INFO] Dispatching to Swarm...")
                dispatch_result = dispatcher.analyze_and_dispatch(logs, repo_path)
                agent_name = dispatch_result.get("agent")
                print(f"[INFO] Assigned Agent: {agent_name} (Category: {dispatch_result.get('category')})")
                
                plan = {}
                model_used = "Unknown"
                
                if agent_name == "ConfigurationAnalyst":
                    plan, model_used = config_analyst.analyze(logs, repo_path)
                elif agent_name == "CodeArchitect":
                    plan, model_used = code_architect.analyze(logs, repo_path)
                else:
                    # Fallback to Generalist (using CodeArchitect for now as it's the smartest)
                    print("[WARN] Unclassified error. Defaulting to CodeArchitect.")
                    plan, model_used = code_architect.analyze(logs, repo_path)

                logs_history.append(f"Agent: {agent_name} | Model: {model_used}")
                
                if "error" in plan:
                    logs_history.append(f"Analysis Error: {plan['error']}")
                    break
                if "explanation" in plan and "target_file" not in plan:
                     logs_history.append(f"Analysis Failed: {plan['explanation']}")
                     break

                # Step 3: Operate
                # Use global surgeon
                patch_success, message = surgeon.apply_fix(plan, repo_path)
                logs_history.append(f"Patch Result: {message}")
                
                if patch_success:
                    files_changed.append(plan.get('target_file'))
                else:
                    break # Stop if we can't apply the fix
        except Exception as e:
            error_trace = traceback.format_exc()
            print(f"[CRITICAL ERROR] Agent Loop Crashed:\n{error_trace}")
            return JSONResponse(
                status_code=500, 
                content={"detail": f"Agent Crash: {str(e)}", "trace": error_trace}
            )

        # Create Pull Request if fix was successful
        pr_url = None
        pr_info = {}
        if status == "fixed":
            print("[INFO] Creating pull request...")
            pr_result = surgeon.create_pull_request(repo_path, run_id)
            print(f"[INFO] PR Result: {pr_result}")
            
            if pr_result.get("success"):
                branch_name = pr_result.get("branch")
                
                # Generate PR URL
                # Use the original repo_url from request if it's a GitHub URL, otherwise try to parse remote
                repo_url_for_pr = request.repo_url
                
                # Clean up URL to get base (remove .git, ensure https)
                if "github.com" in repo_url_for_pr:
                    base_url = repo_url_for_pr.replace(".git", "")
                    if base_url.startswith("git@github.com:"):
                        base_url = base_url.replace("git@github.com:", "https://github.com/")
                    
                    pr_url = f"{base_url}/pull/new/{branch_name}"
                    pr_info = {"branch": branch_name, "pr_url": pr_url}
                else:
                    # Fallback to previous logic if request.repo_url isn't helpful (e.g. local path)
                    try:
                        from git import Repo
                        repo = Repo(repo_path)
                        if repo.remotes:
                            remote_url = repo.remotes.origin.url
                            if "github.com" in remote_url:
                                if remote_url.startswith("https://"):
                                    repo_part = remote_url.replace("https://github.com/", "").replace(".git", "")
                                elif remote_url.startswith("git@github.com:"):
                                    repo_part = remote_url.replace("git@github.com:", "").replace(".git", "")
                                else:
                                    repo_part = None
                                
                                if repo_part:
                                    pr_url = f"https://github.com/{repo_part}/pull/new/{branch_name}"
                                    pr_info = {"branch": branch_name, "pr_url": pr_url}
                    except Exception as e:
                        print(f"[WARN] Could not generate PR URL: {e}")
                        pr_info = {"branch": branch_name, "message": "Branch pushed successfully"}
            else:
                pr_info = {"error": pr_result.get("error", "PR creation failed")}

        return {
            "status": status,
            "run_id": run_id,
            "logs": logs_history,
            "files_changed": list(set(files_changed)),  # Unique files
            "pr_info": pr_info if pr_info else None
        }

    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Cleanup
        try:
            # If we moved into a subdir, we still want to delete the original root
            # But repo_path might point to subdir now.
            # We should delete the run_id folder in WORKSPACES_DIR
            cleanup_path = os.path.join(WORKSPACES_DIR, run_id)
            if os.path.exists(cleanup_path):
                shutil.rmtree(cleanup_path)
        except:
            pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
