# Light Theme Background Generator
from PIL import Image, ImageDraw, ImageFont

def create_light_gradient(width, height):
    """Create a beautiful light gradient"""
    base = Image.new('RGB', (width, height), '#f0f4f8')
    
    # Create soft gradient
    for y in range(height):
        ratio = y / height
        r = int(240 + (224 - 240) * ratio)
        g = int(244 + (247 - 244) * ratio)
        b = int(248 + (251 - 248) * ratio)
        color = (r, g, b)
        draw = ImageDraw.Draw(base)
        draw.line([(0, y), (width, y)], fill=color)
    
    return base

# Create image
width, height = 1000, 700
image = create_light_gradient(width, height)
draw = ImageDraw.Draw(image)

# Add decorative circles
draw.ellipse([700, 50, 950, 300], fill='#e3f2fd', outline='#2196f3', width=4)
draw.ellipse([50, 450, 250, 650], fill='#fff3e0', outline='#ff9800', width=4)

# Add accent bars
draw.rectangle([0, 220, 1000, 226], fill='#4caf50')
draw.rectangle([0, 480, 1000, 486], fill='#2196f3')

# Save
image.save('dashboard_bg.png')
print("✅ Light theme background created!")
print("📁 File: dashboard_bg.png")