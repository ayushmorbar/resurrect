import os
import json
from agents.llm_router import LLMRouter

class ConfigurationAnalyst:
    """
    Specialist agent for fixing configuration and dependency issues.
    Uses fast, efficient models.
    """
    def __init__(self):
        self.llm = LLMRouter()

    def _read_file_content(self, file_path):
        """
        Robustly reads file content, handling binary files and errors.
        """
        try:
            # Check for binary extensions to skip
            binary_extensions = ['.png', '.jpg', '.jpeg', '.gif', '.ico', '.pdf', '.zip', '.tar', '.gz', '.pyc']
            if any(file_path.lower().endswith(ext) for ext in binary_extensions):
                return "Error: Binary file detected. Skipped."

            # Skip node_modules and .git
            if "node_modules" in file_path or ".git" in file_path:
                return "Error: Skipped restricted directory."

            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            return "Error: Binary file detected (UnicodeDecodeError). Skipped."
        except FileNotFoundError:
            return "Error: File not found."
        except Exception as e:
            return f"Error reading file: {str(e)}"

    def analyze(self, logs: str, repo_path: str):
        """
        Analyzes configuration failures.
        """
        print("[ConfigurationAnalyst] Starting analysis...")
        
        # Heuristic: Check package.json if mentioned
        target_file = "package.json"
        file_content = self._read_file_content(os.path.join(repo_path, target_file))
        
        prompt = f"""
        You are a Configuration Expert.
        Analyze the following error logs and the content of {target_file}.
        
        Error Logs:
        {logs}
        
        File Content ({target_file}):
        {file_content}
        
        Identify the configuration error (e.g., missing dependency, wrong script).
        Return a JSON object with the fix:
        {{
            "explanation": "Brief explanation of the issue",
            "target_file": "{target_file}",
            "code_to_replace": "exact string to replace",
            "replacement_code": "new string"
        }}
        Return ONLY JSON.
        """
        
        response, model = self.llm.route_and_generate(prompt, complexity="low")
        
        try:
            # Clean markdown code blocks
            clean_response = response.replace('```json', '').replace('```', '').strip()
            return json.loads(clean_response), model
        except json.JSONDecodeError:
            return {"error": "Failed to parse JSON from LLM response", "raw_response": response}, model
