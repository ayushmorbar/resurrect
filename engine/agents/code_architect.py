import os
import json
import re
from agents.llm_router import LLMRouter

class CodeArchitect:
    """
    Specialist agent for fixing complex code logic and architectural issues.
    Uses high-reasoning models.
    """
    def __init__(self):
        self.llm = LLMRouter()

    def _read_file_content(self, file_path):
        """
        Robustly reads file content.
        """
        try:
            binary_extensions = ['.png', '.jpg', '.jpeg', '.gif', '.ico', '.pdf', '.zip', '.tar', '.gz', '.pyc']
            if any(file_path.lower().endswith(ext) for ext in binary_extensions):
                return "Error: Binary file detected. Skipped."

            if "node_modules" in file_path or ".git" in file_path:
                return "Error: Skipped restricted directory."

            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            return "Error: Binary file detected. Skipped."
        except FileNotFoundError:
            return "Error: File not found."
        except Exception as e:
            return f"Error reading file: {str(e)}"

    def analyze(self, logs: str, repo_path: str):
        """
        Analyzes code logic failures with deep context tracing.
        """
        print("[CodeArchitect] Starting deep analysis...")
        
        # 1. Identify Culprit File from Logs (Simple Regex)
        # Look for file paths in the logs (e.g., /app/src/math.js:10:5)
        # This regex looks for paths that end in .js, .ts, .py, etc., followed by line numbers
        match = re.search(r'(?:/app/|\\app\\)([\w/\\.-]+\.(?:js|ts|jsx|tsx|py))', logs)
        
        culprit_file = match.group(1) if match else None
        
        context_content = ""
        
        if culprit_file:
            print(f"[CodeArchitect] Identified potential culprit: {culprit_file}")
            # Read the culprit file
            full_path = os.path.join(repo_path, culprit_file)
            content = self._read_file_content(full_path)
            context_content += f"--- File: {culprit_file} ---\n{content}\n\n"
            
            # Import Tracing (Simplified for now)
            # If it's a test file, try to find what it imports
            if "test" in culprit_file.lower() or "spec" in culprit_file.lower():
                # Look for imports
                imports = re.findall(r'(?:import.*?from|require\()\s*[\'"]([^\'"]+)[\'"]', content)
                for imp in imports:
                    # Resolve relative imports
                    if imp.startswith('.'):
                        # This is a very basic resolution, might need os.path.normpath
                        # Assuming simple relative path for now
                        dir_name = os.path.dirname(culprit_file)
                        resolved_path = os.path.normpath(os.path.join(dir_name, imp))
                        
                        # Try adding extensions
                        for ext in ['.js', '.ts', '.jsx', '.tsx', '.py']:
                            candidate = resolved_path + ext
                            if os.path.exists(os.path.join(repo_path, candidate)):
                                print(f"[CodeArchitect] Traced import: {candidate}")
                                imported_content = self._read_file_content(os.path.join(repo_path, candidate))
                                context_content += f"--- Imported File: {candidate} ---\n{imported_content}\n\n"
                                break

        prompt = f"""
        You are a Senior Software Architect.
        Analyze the following error logs and the provided code context to fix the logic error.
        
        Error Logs:
        {logs}
        
        Code Context:
        {context_content}
        
        Identify the root cause (e.g., logic bug, off-by-one error, wrong assumption).
        Return a JSON object with the fix:
        {{
            "explanation": "Detailed explanation of the logic error",
            "target_file": "path/to/file/to/fix",
            "code_to_replace": "exact string to replace",
            "replacement_code": "corrected string"
        }}
        Return ONLY JSON.
        """
        
        # Use High Complexity (Reasoning) Model
        response, model = self.llm.route_and_generate(prompt, complexity="high")
        
        try:
            clean_response = response.replace('```json', '').replace('```', '').strip()
            return json.loads(clean_response), model
        except json.JSONDecodeError:
            return {"error": "Failed to parse JSON from LLM response", "raw_response": response}, model
