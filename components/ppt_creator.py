import os
import json
import requests
import math
import time
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
import uuid


# Import image generator and config loader
from .image_generator import generate_image
from .config_loader import load_presentation_style


# Load presentation style configuration
style_config = load_presentation_style()




def get_title_font_size(text: str, slide_type: str) -> int:
    config = style_config[slide_type]
    text_len = len(text)
   
    if slide_type == 'title_slide':
        thresholds = config['thresholds']
        font_sizes = config['font_sizes']
       
        if text_len > thresholds['long']:
            return font_sizes['long_title']
        elif text_len > thresholds['medium']:
            return font_sizes['medium_title']
        else:
            return font_sizes['short_title']
   
    elif slide_type == 'content_slides':
        thresholds = config['title']['thresholds']
        font_sizes = config['title']['font_sizes']
       
        if text_len > thresholds['long']:
            return font_sizes['long']
        elif text_len > thresholds['medium']:
            return font_sizes['medium']
        else:
            return font_sizes['short']
   
    return 28  # Fallback


def get_toc_font_settings(item_count: int) -> tuple:
    toc_config = style_config['table_of_contents']
   
    if item_count > 8:
        return (toc_config['font_sizes']['many_items'],
                toc_config['spacing']['many_items'])
    elif item_count > 5:
        return (toc_config['font_sizes']['medium_items'],
                toc_config['spacing']['medium_items'])
    else:
        return (toc_config['font_sizes']['few_items'],
                toc_config['spacing']['few_items'])




def get_content_font_settings(bullet_count: int, total_chars: int) -> tuple:
    sizing_rules = style_config['content_slides']['content']['sizing_rules']
   
    for rule in sizing_rules:
        condition = rule['condition']
       
        if condition == 'default':
            return (rule['font_size'], rule['spacing'])
       
        # Evaluate condition
        if 'bullets >=' in condition and 'chars >' in condition:
            # e.g., "bullets >= 5 or chars > 700"
            parts = condition.split(' or ')
            bullet_cond = int(parts[0].split('>=')[1].strip())
            char_cond = int(parts[1].split('>')[1].strip())
           
            if bullet_count >= bullet_cond or total_chars > char_cond:
                return (rule['font_size'], rule['spacing'])
       
        elif 'chars >' in condition:
            # e.g., "chars > 400"
            char_cond = int(condition.split('>')[1].strip())
            if total_chars > char_cond:
                return (rule['font_size'], rule['spacing'])
   
    # Fallback
    return (16, 8)




def get_conclusion_font_settings(bullet_count: int, total_chars: int) -> tuple:
    sizing_rules = style_config['conclusion_slide']['sizing_rules']
   
    for rule in sizing_rules:
        condition = rule['condition']
       
        if condition == 'default':
            return (rule['font_size'], rule['spacing'])
       
        # Evaluate condition
        if 'bullets >=' in condition and 'chars >' in condition:
            parts = condition.split(' or ')
            bullet_cond = int(parts[0].split('>=')[1].strip())
            char_cond = int(parts[1].split('>')[1].strip())
           
            if bullet_count >= bullet_cond or total_chars > char_cond:
                return (rule['font_size'], rule['spacing'])
       
        elif 'chars >' in condition:
            char_cond = int(condition.split('>')[1].strip())
            if total_chars > char_cond:
                return (rule['font_size'], rule['spacing'])
   
    # Fallback
    return (20, 14)




def fetch_image(url, retries=3, timeout=30):
    print(f"Downloading image from: {url}")
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
   
    for attempt in range(retries):
        try:
            resp = requests.get(url, timeout=timeout, headers=headers)
            if resp.status_code == 200:
                print("Image downloaded successfully.")
                return resp.content
            else:
                print(f"Image download failed: {resp.status_code}")
        except Exception as e:
            print(f"Image download error (Attempt {attempt+1}): {e}")
        time.sleep(1 * (attempt + 1))
   
    print("Failed to download image after retries.")
    return None




def create_ppt_file(slide_data, include_images=True, theme_color='#003366'):
    try:
        data = json.loads(slide_data)
    except json.JSONDecodeError:
        return None


    prs = Presentation()
   
    # Get slide dimensions from config
    dims = style_config['slide_dimensions']
    prs.slide_width = Inches(dims['width_inches'])
    prs.slide_height = Inches(dims['height_inches'])


    # Helper to convert hex to RGB
    def hex_to_rgb(hex_color):
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


    # Theme Colors
    try:
        r, g, b = hex_to_rgb(theme_color)
        NAVY_BLUE = RGBColor(r, g, b)
    except:
        NAVY_BLUE = RGBColor(0, 51, 102)  # Fallback


    DARK_GRAY = RGBColor(80, 80, 80)


    # 1. Title Slide
    slide_layout = prs.slide_layouts[6]  # Blank
    slide = prs.slides.add_slide(slide_layout)
   
    # Decorative Bar
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(0.5)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = NAVY_BLUE
    shape.line.fill.background()


    # Title
    title_text = data.get('presentation_title', 'Presentation')
    title_box = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(8), Inches(1.5))
    tf = title_box.text_frame
    tf.word_wrap = True
    p = tf.add_paragraph()
    p.text = title_text
    p.font.bold = True
    p.font.color.rgb = NAVY_BLUE
    p.alignment = PP_ALIGN.CENTER
   
    # Dynamic Title Sizing from config
    title_font_size = get_title_font_size(title_text, 'title_slide')
    p.font.size = Pt(title_font_size)


    # Subtitle
    sub_box = slide.shapes.add_textbox(Inches(1), Inches(3.5), Inches(8), Inches(1))
    tf = sub_box.text_frame
    p = tf.add_paragraph()
    p.text = "Generated by AI Agent"
    p.font.size = Pt(20)
    p.font.color.rgb = DARK_GRAY
    p.alignment = PP_ALIGN.CENTER


    # 2. Table of Contents
    slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(slide_layout)
   
    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
    tf = title_box.text_frame
    p = tf.add_paragraph()
    p.text = "Table of Contents"
    p.font.bold = True
    p.font.size = Pt(32)
    p.font.color.rgb = NAVY_BLUE
    p.alignment = PP_ALIGN.CENTER
   
    # Separator Line
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(4), Inches(1.5), Inches(2), Inches(0.05)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = NAVY_BLUE
    line.line.fill.background()


    toc_items = data.get('table_of_contents', [])
    item_count = len(toc_items)
   
    # Dynamic ToC Sizing from config
    toc_font_size, toc_spacing = get_toc_font_settings(item_count)
    toc_font_size = Pt(toc_font_size)
    toc_spacing = Pt(toc_spacing)


    # Two-column layout threshold from config
    two_col_threshold = style_config['table_of_contents']['two_column_threshold']
   
    if item_count > two_col_threshold:
        # Two Column Layout
        mid = math.ceil(item_count / 2)
        col1_items = toc_items[:mid]
        col2_items = toc_items[mid:]
       
        # Column 1
        box1 = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(4), Inches(3))
        tf1 = box1.text_frame
        tf1.word_wrap = True
        for item in col1_items:
            p = tf1.add_paragraph()
            p.text = f"• {item}"
            p.font.size = toc_font_size
            p.space_after = toc_spacing
            p.font.color.rgb = DARK_GRAY
           
        # Column 2
        box2 = slide.shapes.add_textbox(Inches(5.5), Inches(2), Inches(4), Inches(3))
        tf2 = box2.text_frame
        tf2.word_wrap = True
        for item in col2_items:
            p = tf2.add_paragraph()
            p.text = f"• {item}"
            p.font.size = toc_font_size
            p.space_after = toc_spacing
            p.font.color.rgb = DARK_GRAY
    else:
        # Single Column Centered
        box = slide.shapes.add_textbox(Inches(2), Inches(2), Inches(6), Inches(3))
        tf = box.text_frame
        tf.word_wrap = True
        for item in toc_items:
            p = tf.add_paragraph()
            p.text = f"• {item}"
            p.font.size = toc_font_size
            p.space_after = toc_spacing
            p.font.color.rgb = DARK_GRAY
            p.alignment = PP_ALIGN.LEFT


    # 3. Content Slides
    slides_content = data.get('slides', [])
    for i, slide_info in enumerate(slides_content):
        slide = prs.slides.add_slide(prs.slide_layouts[6])


        # Title
        slide_title = slide_info.get('title', 'Slide')
        title_shape = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.8))
        tframe = title_shape.text_frame
        tframe.word_wrap = True
        tp = tframe.paragraphs[0]
        tp.text = slide_title
        tp.font.bold = True
        tp.font.color.rgb = NAVY_BLUE
       
        # Dynamic Title Font from config
        title_font_size = get_title_font_size(slide_title, 'content_slides')
        tp.font.size = Pt(title_font_size)
       
        # Separator Line
        line = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(1.1), Inches(9), Inches(0.03)
        )
        line.fill.solid()
        line.fill.fore_color.rgb = NAVY_BLUE
        line.line.fill.background()


        # Try image download first
        img_data = None
        img_url = None
        if include_images and slide_info.get("image_description"):
            img_url = generate_image(slide_info['image_description'])
            if img_url:
                img_data = fetch_image(img_url)


        has_image = img_data is not None
       
        # Content Layout
        if has_image:
            content_width = 5.0
            image_x = Inches(6.0)
            image_y = Inches(2.0)
            image_w = Inches(3.5)
        else:
            content_width = 9.0


        # Content box
        content_shape = slide.shapes.add_textbox(Inches(0.5), Inches(1.4), Inches(content_width), Inches(3.9))
        tf = content_shape.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.TOP


        bullets = [b.strip() for b in slide_info.get('content', []) if b.strip()]
        if not bullets:
            bullets = ["(No content generated)"]


        # Calculate total text length and bullet count
        total_chars = sum(len(b) for b in bullets)
        bullet_count = len(bullets)
       
        # Get font settings from config
        content_font_size, content_spacing = get_content_font_settings(bullet_count, total_chars)
        content_font_size = Pt(content_font_size)
        content_spacing = Pt(content_spacing)


        for idx, bullet in enumerate(bullets):
            p = tf.add_paragraph()
            p.text = f"• {bullet}"
            p.level = 0
            p.font.size = content_font_size
            p.font.color.rgb = DARK_GRAY
            p.space_before = content_spacing
            p.space_after = content_spacing


        # Image placement
        if has_image:
            try:
                temp_filename = f"temp_img_{i}.jpg"
                with open(temp_filename, 'wb') as f:
                    f.write(img_data)
                pic = slide.shapes.add_picture(temp_filename, image_x, image_y, width=image_w)
                line = pic.line
                line.color.rgb = NAVY_BLUE
                line.width = Pt(2)
                os.remove(temp_filename)
            except Exception as e:
                print(f"Image placement failed: {e}")


    # 4. Conclusion Slide
    conclusion_data = data.get('conclusion', {})
    slide = prs.slides.add_slide(prs.slide_layouts[6])
   
    # Title
    title_shape = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.8))
    tframe = title_shape.text_frame
    tp = tframe.paragraphs[0]
    tp.text = conclusion_data.get('title', 'Conclusion')
    tp.font.bold = True
    tp.font.size = Pt(28)
    tp.font.color.rgb = NAVY_BLUE
   
    # Separator Line
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(1.1), Inches(9), Inches(0.03)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = NAVY_BLUE
    line.line.fill.background()
   
    # Content
    content_shape = slide.shapes.add_textbox(Inches(1), Inches(1.5), Inches(8), Inches(3.5))
    tf = content_shape.text_frame
    tf.word_wrap = True
    conc_points = conclusion_data.get('content', [])
   
    # Dynamic Conclusion Sizing from config
    total_conc_chars = sum(len(p) for p in conc_points)
    conc_count = len(conc_points)
   
    conc_font_size, conc_spacing = get_conclusion_font_settings(conc_count, total_conc_chars)
    conc_font_size = Pt(conc_font_size)
    conc_spacing = Pt(conc_spacing)


    for point in conc_points:
        p = tf.add_paragraph()
        p.text = f"• {point}"
        p.level = 0
        p.font.size = conc_font_size
        p.font.color.rgb = DARK_GRAY
        p.space_after = conc_spacing


    # 5. Thank You Slide
    slide = prs.slides.add_slide(prs.slide_layouts[6])
   
    # Full background color
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = NAVY_BLUE
   
    # Center text box
    txBox = slide.shapes.add_textbox(Inches(2), Inches(2), Inches(6), Inches(2))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.add_paragraph()
    p.text = "Thank You"
    p.font.bold = True
    p.font.size = Pt(54)
    p.font.color.rgb = RGBColor(255, 255, 255)
    p.alignment = PP_ALIGN.CENTER


    unique_id = uuid.uuid4().hex[:6]
    filename = f"generated_presentation_{unique_id}.pptx"
    prs.save(filename)
    return filename


