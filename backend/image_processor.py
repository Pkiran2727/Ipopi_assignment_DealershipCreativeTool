import os
import cv2
import numpy as np
from PIL import Image

def smart_crop(image, target_width, target_height):
    """
    Standard programmatic scale-and-crop (No white space / No stretch).
    This meets the non-AI technical automation requirement.
    """
    original_width, original_height = image.size
    
    target_aspect = target_width / float(target_height)
    image_aspect = original_width / float(original_height)
    
    if image_aspect > target_aspect:
        # Image is wider than target - crop width
        new_width = int(target_aspect * original_height)
        offset = (original_width - new_width) / 2
        crop_box = (offset, 0, original_width - offset, original_height)
    else:
        # Image is taller than target - crop height
        new_height = int(original_width / target_aspect)
        offset = (original_height - new_height) / 2
        crop_box = (0, offset, original_width, original_height - offset)
        
    cropped_img = image.crop(crop_box)
    return cropped_img.resize((target_width, target_height), Image.Resampling.LANCZOS)

def generate_creative(bg_path, dealer_assets_path, target_size, ai_decisions, include_logo=True, custom_logo_path=None):
    """
    Generate a single creative.
    target_size: tuple (width, height)
    ai_decisions: dict with 'panel_alignment' and 'logo_preference'
    """
    bg = Image.open(bg_path).convert("RGBA")
    
    # 1. Smart Crop Background
    w, h = target_size
    base_img = smart_crop(bg, w, h)
    
    # 2. Overlay Dealer Panel
    template_path = os.path.join(dealer_assets_path, "template.png")
    if not os.path.exists(template_path):
        # Fallback if named differently
        pngs = [f for f in os.listdir(dealer_assets_path) if f.endswith('.png') and 'template' in f.lower()]
        if pngs: template_path = os.path.join(dealer_assets_path, pngs[0])
            
    if os.path.exists(template_path):
        panel = Image.open(template_path).convert("RGBA")
        
        # Scale panel to match background width
        panel_w, panel_h = panel.size
        scale = w / float(panel_w)
        new_panel_h = int(panel_h * scale)
        panel = panel.resize((w, new_panel_h), Image.Resampling.LANCZOS)
        
        # Paste panel based on AI alignment
        if ai_decisions.get("panel_alignment") == "top":
            base_img.paste(panel, (0, 0), panel)
        else:
            # Default to bottom
            base_img.paste(panel, (0, h - new_panel_h), panel)
            
    # 3. Add Brand/Dealer Logo
    if include_logo:
        if custom_logo_path and os.path.exists(custom_logo_path):
            logo_path = custom_logo_path
        else:
            pref = ai_decisions.get("logo_preference", "light")
            logo_filename = "logo-light.png" if pref == "light" else "logo-dark.png"
            logo_path = os.path.join(dealer_assets_path, logo_filename)
        
        if os.path.exists(logo_path):
            logo = Image.open(logo_path).convert("RGBA")
            
            # Scale logo
            lw, lh = logo.size
            # Let's make logo 15% of the image width
            logo_target_w = int(w * 0.15)
            scale_logo = logo_target_w / float(lw)
            new_logo_h = int(lh * scale_logo)
            logo = logo.resize((logo_target_w, new_logo_h), Image.Resampling.LANCZOS)
            
            # Place logo opposite to panel
            padding = 40
            if ai_decisions.get("panel_alignment") == "top":
                # Put logo at bottom right
                base_img.paste(logo, (w - logo_target_w - padding, h - new_logo_h - padding), logo)
            else:
                # Put logo at top right
                base_img.paste(logo, (w - logo_target_w - padding, padding), logo)
                
    return base_img.convert("RGB")
