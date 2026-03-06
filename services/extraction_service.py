from llama_index.core import Document
from services.llm_service import llm_service
from services.graph_store import graph_service
import json
import re

class ExtractionService:
    def __init__(self):
        self.llm = llm_service.get_llm()

    async def extract_and_store_graph(self, documents: list):
        """Extract entities and relationships from documents and store in GraphService."""
        for doc in documents:
            text = doc.text
            prompt = f"""
            Extract entities and their relationships from the following text.
            Format the output as a JSON object with two lists: "entities" (each with "id" and "type") and "relationships" (each with "source", "target", and "type").

            Text: {text}

            JSON:
            """
            
            try:
                response = await self.llm.acomplete(prompt)
                content = response.text.strip()
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                
                data = json.loads(content)
                
                # Store in graph
                for entity in data.get("entities", []):
                    graph_service.add_entity(entity["id"], {"type": entity["type"]})
                
                for rel in data.get("relationships", []):
                    graph_service.add_relationship(rel["source"], rel["target"], rel["type"])
                    
            except Exception as e:
                print(f"Failed to extract graph from document: {e}")

extraction_service = ExtractionService()
