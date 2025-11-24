# PPTCreator Logic Module - Orchestration Layer - a thin orchestration layer that imports and re-exports functions from modular components for backward compatibility.
# Import from modular components
from components.image_generator import generate_image
from components.content_creator import generate_slide_content, get_model_info, is_initialized
from components.ppt_creator import create_ppt_file


# Re-export for backward compatibility with app.py
__all__ = [
    'generate_image',
    'generate_slide_content',
    'create_ppt_file',
    'get_model_info',
    'is_initialized'
]


# For compatibility with app.py sidebar checks
client = is_initialized()
model_name = get_model_info()
