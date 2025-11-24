# Configuration Loader Module
import os
import yaml
import json
from typing import Dict, Any


# Cache for loaded configurations
_agent_config_cache = None
_style_config_cache = None
_llm_config_cache = None



# Returns the full path for a config file by joining the base directory with config subfolder.
def get_config_path(filename: str) -> str:
    base_dir = os.path.dirname(os.path.dirname(__file__))
    return os.path.join(base_dir, "config", filename)



# Loads and caches the agent configuration from agents.yaml.
def load_agent_config() -> Dict[str, Any]:
    global _agent_config_cache
   
    if _agent_config_cache is not None:
        return _agent_config_cache
   
    config_path = get_config_path("agents.yaml")
   
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            _agent_config_cache = yaml.safe_load(f)
        return _agent_config_cache
    except FileNotFoundError:
        raise FileNotFoundError(f"Agent config not found at {config_path}")
    except yaml.YAMLError as e:
        raise ValueError(f"Invalid YAML in agent config: {e}")



# Loads and caches presentation style rules from presentation_style.yaml.
def load_presentation_style() -> Dict[str, Any]:
    global _style_config_cache
   
    if _style_config_cache is not None:
        return _style_config_cache
   
    config_path = get_config_path("presentation_style.yaml")
   
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            _style_config_cache = yaml.safe_load(f)
        return _style_config_cache
    except FileNotFoundError:
        raise FileNotFoundError(f"Style config not found at {config_path}")
    except yaml.YAMLError as e:
        raise ValueError(f"Invalid YAML in style config: {e}")




def load_prompt(prompt_filename: str) -> str:
    # Handle both relative and absolute paths to support reusable prompts.
    if os.path.isabs(prompt_filename):
        prompt_path = prompt_filename
    else:
        base_dir = os.path.dirname(os.path.dirname(__file__))
        prompt_path = os.path.join(base_dir, prompt_filename)
   
    try:
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read().strip()
    except FileNotFoundError:
        raise FileNotFoundError(f"Prompt file not found at {prompt_path}")



# Loads and caches LLM model configuration from a JSON file.
def get_llm_config() -> Dict[str, Any]:
    global _llm_config_cache
   
    if _llm_config_cache is not None:
        return _llm_config_cache
   
    config_path = get_config_path("groq_gpt_oss_120_code.json")
   
    try:
        with open(config_path, 'r') as f:
            _llm_config_cache = json.load(f)
        return _llm_config_cache
    except FileNotFoundError:
        raise FileNotFoundError(f"LLM config not found at {config_path}")
    except Exception as e:
        raise ValueError(f"Error loading LLM config: {e}")



# Retrieves model name and base URL from the LLM config file.
def get_model_info() -> Dict[str, str]:
    config_path = get_config_path("groq_gpt_oss_120_code.json")
   
    try:
        with open(config_path, 'r') as f:
            config_list = json.load(f)
       
        if config_list and len(config_list) > 0:
            config = config_list[0]
            return {
                "model": config.get("model", "Unknown"),
                "base_url": config.get("base_url", "Unknown")
            }
    except:
        pass
   
    return {"model": "Unknown", "base_url": "Unknown"}




def clear_cache():
    global _agent_config_cache, _style_config_cache, _llm_config_cache
    _agent_config_cache = None
    _style_config_cache = None
    _llm_config_cache = None