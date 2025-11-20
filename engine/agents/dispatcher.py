import re

class Dispatcher:
    """
    The Brain of the Swarm.
    Analyzes logs to categorize errors and assign the appropriate specialist agent.
    """
    def analyze_and_dispatch(self, logs: str, context_files: list = None):
        """
        Analyzes the failure logs and determines the error category, 
        appropriate agent, and required model complexity.

        Args:
            logs (str): The failure logs from the Observer.
            context_files (list): List of files involved (optional context).

        Returns:
            dict: {
                "category": str,
                "agent": str,
                "complexity": str
            }
        """
        # Normalize logs for easier searching
        logs_lower = logs.lower()

        # 1. Error Categorization
        category = "UNCLASSIFIED"
        
        # Heuristics for Configuration Failures
        config_keywords = [
            'package.json', 'vite.config', 'dockerfile', 
            'webpack.config', 'tsconfig.json', 'requirements.txt',
            'module not found', 'cannot find module'
        ]
        
        if any(keyword in logs_lower for keyword in config_keywords):
            category = "CONFIG_FAIL"
        
        # Heuristics for Code Logic Failures (Override Config if specific assertion errors are present)
        # Often config issues cause crashes, but logic issues cause assertion failures.
        logic_keywords = [
            'expected', 'received', 'typeerror', 'referenceerror', 
            'assertionerror', 'valueerror', 'indexerror', 'keyerror',
            'failed prop type'
        ]
        
        if any(keyword in logs_lower for keyword in logic_keywords):
            category = "CODE_LOGIC_FAIL"

        # 2. Agent Assignment & 3. Model Selection
        if category == "CONFIG_FAIL":
            return {
                "category": category,
                "agent": "ConfigurationAnalyst",
                "complexity": "low"
            }
        elif category == "CODE_LOGIC_FAIL":
            return {
                "category": category,
                "agent": "CodeArchitect",
                "complexity": "high"
            }
        else:
            # Default fallback
            return {
                "category": "UNCLASSIFIED",
                "agent": "Generalist",
                "complexity": "medium"
            }
