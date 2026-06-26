from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageText
from image_config import ImageGenerationConfig

class ImageDrawer:
    """Class to create and manipulate images using Pillow."""
    def __init__(self, image_config: ImageGenerationConfig) -> None:
        self.image_config = image_config
        self.text_bbox = (
            self.image_config.initial_point[0], self.image_config.initial_point[1],
            self.image_config.final_point[0], self.image_config.final_point[1])
        self.text_size = (self.text_bbox[2] - self.text_bbox[0],
                          self.text_bbox[3] - self.text_bbox[1])
        self.font = ImageFont.truetype(self.image_config.font_path, size=self.image_config.font_size)

    def create_image(self, text: str = "", result_path: Path = None) -> Path:
        """Create an image based on the configuration."""
        img = Image.open(self.image_config.image_path)
        draw = ImageDraw.Draw(img)
        lines = self.split_text(draw, text, self.text_size[0], self.font)
        text_obj = ImageText.Text(lines, font=self.font, spacing=20)
        draw.multiline_text((self.text_bbox[0], self.text_bbox[1]),
                            text_obj, fill=self.image_config.color, align="justify")

        # Save the modified image
        result_format = self.image_config.image_path.suffix[1:]  # Get format without dot
        final_image_path = result_path / f"result.{result_format}" or Path(".") / f"output.{result_format}"
        img.save(final_image_path)
        return final_image_path

    def split_text(self, draw: ImageDraw, text: str, max_width: int, font: ImageFont.FreeTypeFont) -> str:
        """Split text into multiple lines based on max width."""
        words = text.split()
        lines = []
        current_line = ""

        for word in words:
            test_line = f"{current_line} {word}".strip()
            bbox = draw.textbbox((0, 0), test_line, font=font, spacing=20, font_size=self.image_config.font_size)
            line_width = bbox[2] - bbox[0]

            if line_width <= max_width:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word

        if current_line:
            lines.append(current_line)

        return "\n".join(lines)