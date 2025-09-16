import openai
import json
import os
import logging
from typing import Dict, List, Any

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self):
        api_key = os.getenv('OPENAI_API_KEY')
        if api_key:
            self.client = openai.OpenAI(api_key=api_key)
            self.enabled = True
        else:
            self.client = None
            self.enabled = False
            logger.warning("OpenAI API key not found. LLM service disabled.")
    
    def is_healthy(self) -> bool:
        """Check if LLM service is healthy"""
        if not self.enabled:
            return False
            
        try:
            # Simple test call
            response = self.client.chat.completions.create(
                model="gpt-5",
                messages=[{"role": "user", "content": "Hello"}]
            )
            return True
        except Exception as e:
            logger.error(f"LLM health check failed: {e}")
            return False
    
    def generate_dashboard_structure(self, requirements: str, uploaded_files: List[Dict] = None) -> Dict:
        """Generate dashboard structure from requirements"""
        
        if not self.enabled:
            # Return mock structure when LLM is disabled
            return {
                "dashboard_title": "Sample Dashboard",
                "description": "Generated from: " + requirements[:100],
                "charts": [
                    {
                        "id": "chart_1",
                        "title": "Sample Line Chart",
                        "type": "line",
                        "metrics": ["revenue"],
                        "dimensions": ["date"],
                        "filters": [],
                        "position": {"x": 0, "y": 0, "w": 6, "h": 4}
                    }
                ],
                "global_filters": [],
                "data_requirements": [
                    {
                        "table_name": "sample_data",
                        "columns": [
                            {"name": "date", "type": "date", "description": "Date column"},
                            {"name": "revenue", "type": "number", "description": "Revenue amount"}
                        ],
                        "row_count": 100
                    }
                ]
            }
        
        # Prepare context from uploaded files
        file_context = ""
        if uploaded_files:
            file_context = "\n\nUploaded files context:\n"
            for file_info in uploaded_files:
                file_context += f"- {file_info.get('name', 'Unknown')}: {file_info.get('preview', '')[:200]}...\n"
        
        prompt = f"""
        Create a Superset dashboard configuration based on these requirements:
        {requirements}
        {file_context}
        
        Return a JSON object with the following structure:
        {{
            "dashboard_title": "string",
            "description": "string", 
            "charts": [
                {{
                    "id": "unique_chart_id",
                    "title": "Chart Title",
                    "type": "line|bar|pie|table|big_number_total|area|scatter",
                    "metrics": ["metric_name"],
                    "dimensions": ["dimension_name"],
                    "filters": ["filter_column"],
                    "position": {{"x": 0, "y": 0, "w": 6, "h": 4}},
                    "description": "Chart description"
                }}
            ],
            "global_filters": [
                {{
                    "name": "filter_name",
                    "type": "select|date_range|text",
                    "column": "column_name",
                    "default_value": "value"
                }}
            ],
            "data_requirements": [
                {{
                    "table_name": "table_name",
                    "columns": [
                        {{"name": "column_name", "type": "string|number|date", "description": "column description"}}
                    ],
                    "row_count": 1000
                }}
            ]
        }}
        
        Guidelines:
        - Use realistic metric and dimension names
        - Position charts in a logical grid layout (w=width, h=height, max w=12)
        - Include appropriate chart types for the data
        - Generate between 2-6 charts per dashboard
        - Include relevant global filters
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "You are an expert dashboard designer. You MUST return valid JSON only. Do not include any text before or after the JSON. Do not wrap in markdown code blocks."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            
            # Clean and parse JSON response
            dashboard_config = self._parse_json_response(content)
            
            logger.info(f"Generated dashboard structure: {dashboard_config.get('dashboard_title', 'Unknown')}")
            return dashboard_config
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM JSON response: {e}")
            raise ValueError("LLM returned invalid JSON")
        except Exception as e:
            logger.error(f"Error generating dashboard structure: {e}")
            raise
    
    def generate_synthetic_data(self, dashboard_config: Dict, uploaded_files: List[Dict] = None) -> Dict:
        """Generate synthetic data based on dashboard requirements"""
        
        if not self.enabled:
            # Return mock data when LLM is disabled
            return {
                "sample_data": [
                    "INSERT INTO sample_data (date, revenue, region) VALUES ('2024-01-01', 10000, 'North');",
                    "INSERT INTO sample_data (date, revenue, region) VALUES ('2024-02-01', 12000, 'South');",
                    "INSERT INTO sample_data (date, revenue, region) VALUES ('2024-03-01', 15000, 'East');"
                ]
            }
        
        data_requirements = dashboard_config.get('data_requirements', [])
        
        # Build simplified prompt for data generation
        prompt = f"""Generate synthetic SQL INSERT statements for this dashboard.

Dashboard: {dashboard_config.get('dashboard_title', 'Dashboard')}

Required tables and columns:
{json.dumps(data_requirements, indent=2)}

Return ONLY a JSON object in this exact format:
{{
  "table_name_1": [
    "INSERT INTO table_name_1 (col1, col2) VALUES ('value1', 123);",
    "INSERT INTO table_name_1 (col1, col2) VALUES ('value2', 456);"
  ],
  "table_name_2": [
    "INSERT INTO table_name_2 (col1, col2) VALUES ('value3', 789);"
  ]
}}

Guidelines:
- Generate {data_requirements[0].get('row_count', 50) if data_requirements else 50} rows per table
- Use realistic sample data
- Ensure proper SQL syntax
- Return ONLY the JSON object, no other text"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "You are a data generator. You MUST return valid JSON only. Do not include any text before or after the JSON. Do not wrap in markdown code blocks."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            synthetic_data = self._parse_json_response(content)
            
            logger.info(f"Generated synthetic data for {len(synthetic_data)} tables")
            return synthetic_data
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse synthetic data JSON: {e}")
            raise ValueError("LLM returned invalid JSON for synthetic data")
        except Exception as e:
            logger.error(f"Error generating synthetic data: {e}")
            raise
    
    def process_refinement(self, current_config: Dict, refinement_request: str) -> Dict:
        """Process refinement request and update dashboard config"""
        
        if not self.enabled:
            # Return original config when LLM is disabled
            logger.info("LLM disabled, returning original config")
            return current_config
        
        prompt = f"""
        Current dashboard configuration:
        {json.dumps(current_config, indent=2)}
        
        User refinement request: "{refinement_request}"
        
        Update the dashboard configuration to implement the requested changes.
        Return the complete updated JSON configuration.
        
        Possible changes:
        - Modify chart positions/sizes
        - Change chart types
        - Add/remove filters
        - Update chart titles or descriptions
        - Add new charts (if data supports it)
        
        Maintain the same JSON structure as the original configuration.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "You are a dashboard configuration editor. You MUST return valid JSON only. Do not include any text before or after the JSON."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            updated_config = self._parse_json_response(content)
            
            logger.info(f"Processed refinement: {refinement_request[:50]}...")
            return updated_config
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse refinement JSON: {e}")
            raise ValueError("LLM returned invalid JSON for refinement")
        except Exception as e:
            logger.error(f"Error processing refinement: {e}")
            raise
    
    def _parse_json_response(self, content: str) -> Dict:
        """Parse JSON from LLM response, handling common formatting issues"""
        logger.info(f"Attempting to parse LLM response (first 200 chars): {content[:200]}...")
        
        try:
            # First try parsing as-is
            return json.loads(content)
        except json.JSONDecodeError:
            logger.warning("Failed to parse as direct JSON, trying to extract from markdown...")
            
            # Try to extract JSON from markdown code blocks
            import re
            json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', content, re.DOTALL)
            if json_match:
                try:
                    logger.info("Found JSON in markdown code block")
                    return json.loads(json_match.group(1))
                except json.JSONDecodeError:
                    logger.warning("JSON in markdown was still invalid")
            
            # Try to find JSON-like content between first { and last }
            start_idx = content.find('{')
            end_idx = content.rfind('}')
            if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                try:
                    json_str = content[start_idx:end_idx + 1]
                    logger.info(f"Attempting to parse extracted JSON: {json_str[:100]}...")
                    return json.loads(json_str)
                except json.JSONDecodeError as e:
                    logger.warning(f"Extracted JSON still invalid: {e}")
            
            # If all else fails, log the full content and raise error
            logger.error(f"Could not parse JSON from LLM response. Full content: {content}")
            raise json.JSONDecodeError("Could not extract valid JSON from LLM response", content, 0)