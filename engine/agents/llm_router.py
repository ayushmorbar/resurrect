import os
import litellm
from litellm import completion

# Suppress litellm verbose logging
litellm.verbose = False

class LLMRouter:
    """
    The Intelligence Gateway.
    Routes prompts to the appropriate LLM based on complexity and availability.
    """
    def __init__(self):
        # Configuration for Model Tiers
        # Using 'gemini/' prefix for Google models to ensure litellm recognizes them
        self.models_fast = ["gemini/gemini-1.5-flash", "deepseek-coder"]
        self.models_reasoning = ["gemini/gemini-1.5-pro-latest", "gpt-4o-2024-05-13"]

    def route_and_generate(self, prompt: str, complexity: str = "medium", is_visual: bool = False):
        """
        Routes the prompt to the best model and handles fallbacks.

        Args:
            prompt (str): The input prompt.
            complexity (str): 'low', 'medium', or 'high'.
            is_visual (bool): Whether the task involves image analysis (not fully implemented yet).

        Returns:
            tuple: (response_text (str), model_used (str))
        """
        # 1. Select Model Tier
        if complexity == "low":
            candidate_models = self.models_fast
        else:
            # Default to reasoning models for medium/high complexity
            candidate_models = self.models_reasoning

        # 2. Try Models in Sequence (Fallback Logic)
        last_error = None
        
        for model in candidate_models:
            try:
                print(f"[LLM Router] Attempting generation with {model}...")
                
                # Prepare messages
                messages = [{"role": "user", "content": prompt}]
                
                # Execute Call
                response = completion(
                    model=model,
                    messages=messages,
                    temperature=0.2 # Low temperature for code generation
                )
                
                # Extract Content
                content = response.choices[0].message.content
                
                if content:
                    print(f"[LLM Router] Success with {model}")
                    return content, model
                
            except Exception as e:
                print(f"[LLM Router] Model {model} failed: {str(e)}")
                last_error = e
                continue # Try next model

        # 3. If all fail
        error_msg = f"All models failed. Last error: {str(last_error)}"
        print(f"[LLM Router] CRITICAL: {error_msg}")
        raise Exception(error_msg)
