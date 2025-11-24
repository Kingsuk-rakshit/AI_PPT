import os
import json
import asyncio
import logging
from datetime import datetime
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_ext.models.openai import OpenAIChatCompletionClient


# Import configuration loader
from .config_loader import load_agent_config, load_prompt, get_model_info


# Setup logging
logs_dir = os.path.join(os.path.dirname(__file__), "..", "logs")
os.makedirs(logs_dir, exist_ok=True)


log_filename = os.path.join(logs_dir, f"autogen_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_filename, encoding='utf-8'),
        logging.StreamHandler()
    ]
)


logger = logging.getLogger("AutoGen_PPTCreator")


# Load configuration
config_path = os.path.join(os.path.dirname(__file__), "..", "config", "groq_gpt_oss_120_code.json")


model_client = None
model_name = "Unknown"


logger.info("="*80)
logger.info("Starting PPT Creator")
logger.info(f"Log file: {log_filename}")
logger.info("="*80)


try:
    logger.info(f"Loading config from: {config_path}")
    with open(config_path, 'r') as f:
        config_list = json.load(f)
   
    if config_list and len(config_list) > 0:
        config = config_list[0]
        api_key = config.get("api_key")
        model_name = config.get("model", "openai/gpt-oss-120b")
        base_url = config.get("base_url", "https://api.groq.com/openai/v1")
       
        logger.info(f"Model: {model_name}")
        logger.info(f"Base URL: {base_url}")
       
        if api_key and api_key != "YOUR_API_KEY_HERE":
            model_client = OpenAIChatCompletionClient(
                model=model_name,
                api_key=api_key,
                base_url=base_url,
                model_capabilities={
                    "json_output": True,
                    "vision": False,
                    "function_calling": True,
                    "structured_output": True,
                }
            )
            logger.info("✓ Model client initialized")
        else:
            logger.error("Invalid or missing API key")
except Exception as e:
    logger.error(f"Error loading config: {e}", exc_info=True)




def create_agents_from_config(model_client):
    #Create agents dynamically from agents.yaml configuration
    logger.info("Creating agents from configuration...")
   
    try:
        agent_config = load_agent_config()
        agents = []
       
        for agent_key, agent_def in agent_config['agents'].items():
            logger.info(f"Creating agent: {agent_def['name']}")
           
            # Load system message from file
            system_message = load_prompt(agent_def['system_message_file'])
           
            # Create AssistantAgent
            agent = AssistantAgent(
                name=agent_def['name'],
                model_client=model_client,
                system_message=system_message,
                description=agent_def.get('description', '')
            )
           
            agents.append(agent)
            logger.info(f"✓ Created {agent_def['name']}")
       
        logger.info(f"Successfully created {len(agents)} agents")
        return agents, agent_config['orchestration']
       
    except Exception as e:
        logger.error(f"Error creating agents: {e}", exc_info=True)
        raise




async def generate_content_async(topic, feedback=None, current_content=None):
    #Generate presentation content using 3-agent orchestration
    logger.info("-"*80)
    logger.info("GENERATING PRESENTATION")
    logger.info(f"Topic: {topic}")
    logger.info(f"Feedback mode: {feedback is not None}")
    logger.info("-"*80)
   
    if not model_client:
        return "Error: Model client not initialized."
   
    try:
        # Create agents from configuration
        agents, orchestration_config = create_agents_from_config(model_client)
       
        if not agents:
            return "Error: No agents created from configuration"
       
        # Build user prompt
        if feedback and current_content:
            user_prompt = f"Current Content: {current_content}\nUser Feedback: {feedback}\nRefine based on feedback."
            logger.info("Mode: REFINEMENT")
        else:
            user_prompt = f"Create a presentation about: {topic}"
            logger.info("Mode: NEW PRESENTATION")
       
        logger.info(f"Using {len(agents)} agents in RoundRobinGroupChat")
        logger.info(f"Max turns: {orchestration_config.get('max_turns', 10)}")
       
        # Create RoundRobinGroupChat
        team = RoundRobinGroupChat(
            participants=agents,
            max_turns=orchestration_config.get('max_turns', 10)
        )
       
        logger.info("="*80)
        logger.info("STARTING 3-AGENT COLLABORATION")
        logger.info("="*80)
       
        result = await team.run(task=user_prompt)
       
        logger.info("="*80)
        logger.info("AGENT COLLABORATION COMPLETED")
        logger.info("="*80)
       
        # Extract JSON from result - search through all messages
        logger.info("Extracting JSON from result...")
       
        if hasattr(result, 'messages') and result.messages:
            logger.info(f"Found {len(result.messages)} messages")
           
            # Search through all messages for JSON (not just the last one)
            for idx, message in enumerate(reversed(result.messages)):
                msg_content = message.content if hasattr(message, 'content') else str(message)
                logger.info(f"Checking message {len(result.messages) - idx}...")
               
                # Try to extract JSON from this message
                test_content = msg_content
               
                # Clean up markdown code fences if present
                if "```json" in test_content:
                    test_content = test_content.split("```json")[1].split("```")[0].strip()
                elif "```" in test_content:
                    test_content = test_content.split("```")[1].split("```")[0].strip()
               
                # Try to parse as JSON
                try:
                    parsed = json.loads(test_content)
                    if "presentation_title" in parsed and "slides" in parsed:
                        logger.info(f"✓ Found valid JSON in message {len(result.messages) - idx}")
                        logger.info(f"✓ Title: {parsed['presentation_title']}")
                        logger.info(f"✓ Slides: {len(parsed.get('slides', []))}")
                        logger.info("SUCCESS!")
                        return test_content
                except (json.JSONDecodeError, TypeError):
                    continue
       
        logger.error("No valid JSON produced in any message")
        return "Error: No valid JSON output."
       
    except Exception as e:
        logger.error(f"Exception: {e}", exc_info=True)
        return f"Error: {str(e)}"




def generate_slide_content(topic, feedback=None, current_content=None):
    logger.info("generate_slide_content() called")
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(generate_content_async(topic, feedback, current_content))
            return result
        finally:
            # Cancel any pending tasks to avoid warnings
            pending = asyncio.all_tasks(loop)
            for task in pending:
                task.cancel()
            # Give tasks a chance to cancel
            loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))
            loop.close()
    except Exception as e:
        logger.error(f"Sync wrapper error: {e}", exc_info=True)
        return f"Error: {str(e)}"




def get_model_info():
    # Return model information
    return model_name




def is_initialized():
    # Check if initialized
    return model_client is not None
