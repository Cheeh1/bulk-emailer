"""
Template engine for loading, rotating, and rendering email templates.
"""
import os
import random
import re
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class EmailTemplate:
    """Represents an email template."""
    filename: str
    subject: str
    body: str


class TemplateEngine:
    """Manages email template loading, rotation, and rendering."""
    
    def __init__(self, templates_dir: str = "templates/"):
        """Initialize template engine.
        
        Args:
            templates_dir: Directory containing template files
        """
        self.templates_dir = templates_dir
        self.templates: List[EmailTemplate] = []
        self._load_templates()
    
    def _load_templates(self) -> None:
        """Load all templates from the templates directory."""
        if not os.path.exists(self.templates_dir):
            raise FileNotFoundError(f"Templates directory not found: {self.templates_dir}")
        
        template_files = [f for f in os.listdir(self.templates_dir) if f.endswith('.txt')]
        
        if not template_files:
            raise ValueError(f"No template files found in {self.templates_dir}")
        
        for filename in sorted(template_files):
            filepath = os.path.join(self.templates_dir, filename)
            
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                
                # Parse template - first line is subject, rest is body
                lines = content.split('\n', 1)
                
                if len(lines) < 2:
                    print(f"Warning: Template {filename} missing body, skipping")
                    continue
                
                # Extract subject (remove "Subject: " prefix if present)
                subject = lines[0].strip()
                if subject.lower().startswith('subject:'):
                    subject = subject[8:].strip()
                
                body = lines[1].strip()
                
                template = EmailTemplate(
                    filename=filename,
                    subject=subject,
                    body=body
                )
                
                self.templates.append(template)
                
            except Exception as e:
                print(f"Warning: Could not load template {filename}: {e}")
        
        if not self.templates:
            raise ValueError("No valid templates were loaded")
        
        print(f"Loaded {len(self.templates)} templates: {[t.filename for t in self.templates]}")
    
    def get_random_template(self) -> EmailTemplate:
        """Get a random template from the pool.
        
        Returns:
            Random email template
        """
        return random.choice(self.templates)
    
    def get_template_by_name(self, filename: str) -> Optional[EmailTemplate]:
        """Get a specific template by filename.
        
        Args:
            filename: Name of the template file
            
        Returns:
            EmailTemplate if found, None otherwise
        """
        for template in self.templates:
            if template.filename == filename:
                return template
        return None
    
    def render(self, template: EmailTemplate, variables: Dict[str, str]) -> tuple[str, str]:
        """Render a template with the provided variables.
        
        Args:
            template: Template to render
            variables: Dictionary of variable names and values
            
        Returns:
            Tuple of (rendered_subject, rendered_body)
        """
        # Add some default variables if not provided
        default_vars = {
            'sender_name': variables.get('sender_name', 'Team'),
            'first_name': variables.get('first_name', 'there'),
            'last_name': variables.get('last_name', ''),
            'company': variables.get('company', 'your company'),
            'custom_note': variables.get('custom_note', 'your recent work'),
            'value_prop': variables.get('value_prop', 'productivity and efficiency')
        }
        
        # Merge provided variables with defaults
        render_vars = {**default_vars, **variables}
        
        # Render subject
        subject = template.subject
        for key, value in render_vars.items():
            subject = subject.replace(f'{{{{{key}}}}}', value)
        
        # Render body
        body = template.body
        for key, value in render_vars.items():
            body = body.replace(f'{{{{{key}}}}}', value)
        
        # Add unsubscribe footer if not present
        if 'unsubscribe' not in body.lower():
            body += "\n\n---\nIf you'd rather not hear from me, just reply with \"unsubscribe\"."
        
        return subject, body
    
    def get_template_count(self) -> int:
        """Get number of loaded templates.
        
        Returns:
            Number of templates
        """
        return len(self.templates)
    
    def get_template_names(self) -> List[str]:
        """Get list of template filenames.
        
        Returns:
            List of template filenames
        """
        return [t.filename for t in self.templates]
