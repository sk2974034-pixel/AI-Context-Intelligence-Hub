import re
import unicodedata

class TextCleaner:
    @staticmethod
    def clean(text: str) -> str:
        """
        Cleans raw text by normalizing unicode, removing control characters,
        and reducing duplicate blank lines/spaces while preserving 
        basic structure like headings and tables.
        """
        if not text:
            return ""
            
        # 1. Normalize Unicode (NFKC)
        text = unicodedata.normalize("NFKC", text)
        
        # 2. Remove control characters except newline and tab
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
        
        # 3. Process line by line to preserve table structures and headings
        lines = text.split('\n')
        cleaned_lines = []
        for line in lines:
            stripped = line.rstrip()
            # If line is a Markdown table row or heading, preserve spacing inside
            if '|' in stripped or stripped.startswith(('#', '==', '--', '*-', '* ', '- ', '1. ')):
                cleaned_lines.append(stripped)
            else:
                # Preserve leading indent up to 4 spaces, clean internal spaces
                leading_spaces = len(stripped) - len(stripped.lstrip(' '))
                indent = ' ' * min(leading_spaces, 4)
                content = re.sub(r' {2,}', ' ', stripped.lstrip(' '))
                cleaned_lines.append(f"{indent}{content}" if content else "")
        
        text = '\n'.join(cleaned_lines)
        
        # 4. Reduce duplicate blank lines (more than 2 consecutive newlines become 2)
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        return text.strip()

# Helper function for easy importing
def clean_text(text: str) -> str:
    return TextCleaner.clean(text)
