### AI-powered multi-agent PowerPoint presentation generator

Create professional, customized `.pptx` files from any topic using AI-driven content planning, enhancement, quality review, and image generation.

## Features
* **Multi-agent collaboration:** Planner, Content Enhancer, and Reviewer work in a round-robin workflow for robust results.
* **Configurable styles:** Easily control fonts, colors, dimensions, and layout from YAML and JSON configs.
* **Image generation:** Auto-select images for slides, using stock photo queries and the Pexels API.
* **Robust validation:** Output strictly follows a pre-defined JSON schema for consistency and compatibility.
* **Feedback loop:** Edit or refine presentation draft before generating the final `.pptx`.

## Project Structure
```text
PPTCreator/
│
├── components/
│   ├── config_loader.py
│   ├── content_creator.py
│   ├── image_generator.py
│   ├── ppt_creator.py
├── config/
│   ├── agents.yaml
│   ├── presentation_style.yaml
│   ├── prompts/
│       ├── planner.txt
│       ├── content_enhancer.txt
│       ├── reviewer.txt
│       ├── presentation_creator.txt
├── app.py
├── logic.py
├── README.md
└── requirements.txt

## Agents & Workflow

* **planneragent:** Plans initial structure and slide breakdown for the given topic.
* **contentagent:** Enhances and details bullets/content for each slide.
* **revieweragent:** Validates, ensures proper JSON schema, and fixes quality issues.
* **Orchestration:** RoundRobin cycle managed by the autogen AG2 agent framework.
* **Prompts:** Loaded dynamically from prompt files; content is iteratively refined and validated.
