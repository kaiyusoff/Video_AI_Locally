"""
Query Router
Analyzes user queries and routes to appropriate MCP servers
"""

import re
from typing import Dict, List, Any
from loguru import logger


class QueryRouter:
    """
    Routes user queries to appropriate MCP servers based on intent classification
    """
    
    def __init__(self):
        # Intent patterns (can be replaced with LLM-based classification)
        self.intent_patterns = {
            "transcription": [
                r"transcribe",
                r"what (was |did )?(they |he |she )?say",
                r"speech to text",
                r"audio",
                r"spoken",
                r"dialogue",
                r"conversation"
            ],
            "vision": [
                r"what('s| is) (in |shown)",
                r"describe",
                r"what (can you )?see",
                r"what (is )?happening",
                r"show me",
                r"tell me about",
                r"analyze",
                r"explain",
                r"content"
            ],
            "object_detection": [
                r"what objects",
                r"identify",
                r"detect",
                r"visible",
                r"shown",
                r"appears",
                r"in the (video|frame)"
            ],
            "ocr": [
                r"text in",
                r"read the",
                r"extract text",
                r"written",
                r"words",
                r"captions"
            ],
            "graph_detection": [
                r"graph",
                r"chart",
                r"plot",
                r"diagram",
                r"visualization",
                r"data (shown|displayed)"
            ],
            "document_generation": [
                r"create (a )?(pdf|powerpoint|ppt|presentation|report)",
                r"generate (a )?(pdf|powerpoint|ppt|presentation|report)",
                r"make (a )?(pdf|powerpoint|ppt|presentation|report)",
                r"export to",
                r"save as"
            ],
            "summarization": [
                r"summarize",
                r"summary",
                r"key points",
                r"main ideas",
                r"overview",
                r"brief"
            ]
        }
        
        self.confidence_threshold = 0.5
        logger.info("QueryRouter initialized with pattern-based intent classification")
    
    async def route_query(self, query: str, context: Dict = None) -> Dict[str, Any]:
        """
        Analyze query and determine which MCP servers to invoke
        
        Args:
            query: User's natural language query
            context: Previous conversation context (includes video_id if available)
            
        Returns:
            Dictionary with routing information
        """
        query_lower = query.lower()
        context = context or {}
        
        # Check if we have video context - if so, be more lenient
        has_video_context = context.get('video_id') is not None
        
        # Detect intents
        intents = []
        confidence_scores = {}
        
        for intent, patterns in self.intent_patterns.items():
            score = self._calculate_intent_score(query_lower, patterns)
            if score > 0:
                confidence_scores[intent] = score
                if score >= self.confidence_threshold:
                    intents.append(intent)
        
        # Calculate overall confidence
        max_confidence = max(confidence_scores.values()) if confidence_scores else 0.0
        
        # Determine if clarification is needed
        needs_clarification = False
        clarification_question = ""
        clarification_options = []
        
        # If we have video context, be more permissive - don't ask for clarification
        if has_video_context:
            # If no clear intent detected, default to vision analysis
            if not intents:
                intents = ["vision"]
                max_confidence = 0.8
                logger.info("No specific intent detected, defaulting to vision analysis (video context available)")
            # Don't ask for clarification even with multiple intents - just use them all
            needs_clarification = False
        else:
            # Without video context, use stricter rules
            # If multiple high-confidence intents or low confidence overall
            if len(intents) > 3 or (intents and max_confidence < 0.7):
                needs_clarification = True
                clarification_question, clarification_options = self._generate_clarification(
                    query, intents, confidence_scores
                )
            
            # If no intents detected, try to provide helpful suggestions
            if not intents:
                intents = ["general"]
                needs_clarification = True
                clarification_question = "I can help you with several tasks. What would you like to do with this video?"
                clarification_options = [
                    "Transcribe the audio",
                    "Analyze visual content (objects, scenes)",
                    "Extract text and graphs",
                    "Create a summary document (PDF/PPT)"
                ]
        
        result = {
            "intents": intents,
            "confidence": max_confidence,
            "confidence_scores": confidence_scores,
            "needs_clarification": needs_clarification,
            "clarification_question": clarification_question,
            "clarification_options": clarification_options
        }
        
        logger.info(f"Query routed - Intents: {intents}, Confidence: {max_confidence:.2f}")
        
        return result
    
    def _calculate_intent_score(self, query: str, patterns: List[str]) -> float:
        """Calculate confidence score for an intent based on pattern matching"""
        matches = 0
        for pattern in patterns:
            if re.search(pattern, query):
                matches += 1
        
        # Simple scoring: percentage of patterns matched
        return matches / len(patterns) if patterns else 0.0
    
    def _generate_clarification(
        self,
        query: str,
        intents: List[str],
        scores: Dict[str, float]
    ) -> tuple:
        """Generate clarification question and options"""
        
        # Sort intents by confidence
        sorted_intents = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        top_intents = [intent for intent, score in sorted_intents[:3] if score > 0.3]
        
        # Generate question
        question = "I detected multiple possible tasks. Which would you like me to prioritize?"
        
        # Generate options
        intent_labels = {
            "transcription": "Transcribe the video audio",
            "object_detection": "Identify objects in the video",
            "ocr": "Extract text from the video",
            "graph_detection": "Detect and describe graphs/charts",
            "document_generation": "Generate a document (PDF/PowerPoint)",
            "summarization": "Create a summary of the content"
        }
        
        options = [intent_labels.get(intent, intent) for intent in top_intents]
        
        # Add "all of the above" option if multiple intents
        if len(options) > 1:
            options.append("All of the above")
        
        return question, options
