import re
from typing import Dict, Optional, List
from enum import Enum

class QueryType(Enum):
    """Types of queries the system can handle"""
    INFO_RETRIEVAL = "info_retrieval"      # General data questions
    ANOMALY_CHECK = "anomaly_check"        # Is something anomalous?
    ROOT_CAUSE = "root_cause"              # Why is something happening?
    COMPARISON = "comparison"              # Compare metrics
    TREND_ANALYSIS = "trend_analysis"      # Historical trends
    UNKNOWN = "unknown"                    # Unsupported query

class QueryClassifier:
    """Classifies natural language queries into different types"""
    
    def __init__(self):
        # Root cause indicators
        self.root_cause_indicators = [
            r'\bwhy\b', r'\bcause\b', r'\bcaused\b', r'\breason\b', r'\broot\b',
            r'\btrigger\b', r'\btriggered\b', r'\blead\b', r'\bled\b', r'\bresult\b',
            r'\bresulted\b', r'\bimpact\b', r'\baffect\b', r'\baffected\b'
        ]
        
        # Anomaly check indicators
        self.anomaly_check_indicators = [
            r'\bis\s+\w+\s+anomalous\b', r'\bis\s+\w+\s+abnormal\b', r'\bis\s+\w+\s+unusual\b',
            r'\banomalous\b', r'\babnormal\b', r'\bunusual\b', r'\bstrange\b', r'\bodd\b',
            r'\bproblem\b', r'\bissue\b', r'\bconcern\b', r'\btrouble\b', r'\bwrong\b',
            r'\bdeclining\b', r'\bdecreasing\b', r'\bdropping\b', r'\bfalling\b'
        ]
        
        # Information retrieval indicators
        self.info_indicators = [
            r'\bwhat\b', r'\bhow\b', r'\btell\b', r'\bshow\b', r'\bget\b',
            r'\bdisplay\b', r'\bview\b', r'\bsee\b', r'\blook\b', r'\bfind\b',
            r'\bsearch\b', r'\bquery\b', r'\bdata\b', r'\binformation\b'
        ]
        
        # Comparison indicators
        self.comparison_indicators = [
            r'\bcompare\b', r'\bversus\b', r'\bvs\b', r'\bagainst\b', r'\bthan\b',
            r'\bhigher\b', r'\blower\b', r'\bbetter\b', r'\bworse\b', r'\bmore\b',
            r'\bless\b', r'\bdifference\b', r'\bcontrast\b'
        ]
        
        # Trend analysis indicators
        self.trend_indicators = [
            r'\btrend\b', r'\bhistory\b', r'\bhistorical\b', r'\bover\s+time\b',
            r'\bprogress\b', r'\bgrowth\b', r'\bchange\b', r'\bevolution\b',
            r'\bpattern\b', r'\bdevelopment\b'
        ]
    
    def classify_query(self, query: str) -> QueryType:
        """Classify the type of query"""
        query_lower = query.lower()
        
        # Check for root cause queries first (highest priority)
        for pattern in self.root_cause_indicators:
            if re.search(pattern, query_lower):
                return QueryType.ROOT_CAUSE
        
        # Check for anomaly check queries
        for pattern in self.anomaly_check_indicators:
            if re.search(pattern, query_lower):
                return QueryType.ANOMALY_CHECK
        
        # Check for comparison queries
        for pattern in self.comparison_indicators:
            if re.search(pattern, query_lower):
                return QueryType.COMPARISON
        
        # Check for trend analysis queries
        for pattern in self.trend_indicators:
            if re.search(pattern, query_lower):
                return QueryType.TREND_ANALYSIS
        
        # Check for information retrieval queries
        for pattern in self.info_indicators:
            if re.search(pattern, query_lower):
                return QueryType.INFO_RETRIEVAL
        
        # Default to info retrieval for general queries
        return QueryType.INFO_RETRIEVAL
    
    def get_query_intent(self, query: str) -> Dict:
        """Get detailed intent analysis of the query"""
        query_type = self.classify_query(query)
        
        intent = {
            'type': query_type,
            'confidence': self._calculate_confidence(query, query_type),
            'suggestions': self._get_suggestions(query_type)
        }
        
        return intent
    
    def _calculate_confidence(self, query: str, query_type: QueryType) -> float:
        """Calculate confidence score for classification"""
        query_lower = query.lower()
        matches = 0
        total_patterns = 0
        
        if query_type == QueryType.ROOT_CAUSE:
            patterns = self.root_cause_indicators
        elif query_type == QueryType.ANOMALY_CHECK:
            patterns = self.anomaly_check_indicators
        elif query_type == QueryType.COMPARISON:
            patterns = self.comparison_indicators
        elif query_type == QueryType.TREND_ANALYSIS:
            patterns = self.trend_indicators
        else:
            patterns = self.info_indicators
        
        for pattern in patterns:
            total_patterns += 1
            if re.search(pattern, query_lower):
                matches += 1
        
        return matches / total_patterns if total_patterns > 0 else 0.0
    
    def _get_suggestions(self, query_type: QueryType) -> List[str]:
        """Get example queries for the detected type"""
        suggestions = {
            QueryType.ROOT_CAUSE: [
                "Why is revenue declining for Smartphone?",
                "What caused the anomaly in customer count for iPhone?",
                "What's the root cause of AOV issues in Berlin?"
            ],
            QueryType.ANOMALY_CHECK: [
                "Is AOV anomalous for Nuremberg?",
                "Are there any problems with revenue in Germany?",
                "Check if customer count is abnormal for Galaxy"
            ],
            QueryType.INFO_RETRIEVAL: [
                "What's the current AOV for Berlin?",
                "Show me revenue data for Smartphone",
                "Get customer count for iPhone"
            ],
            QueryType.COMPARISON: [
                "Compare AOV between Berlin and Munich",
                "How does revenue in Germany compare to France?",
                "Which product has better performance: iPhone or Galaxy?"
            ],
            QueryType.TREND_ANALYSIS: [
                "Show me revenue trends for Smartphone",
                "What's the historical pattern of AOV in Berlin?",
                "How has customer count changed over time for iPhone?"
            ]
        }
        
        return suggestions.get(query_type, ["Try asking about specific metrics and dimensions"])
