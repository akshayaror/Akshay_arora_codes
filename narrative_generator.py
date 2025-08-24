#!/usr/bin/env python3
"""
Clean Business Narrative Generator
Generates concise, business-focused summaries for all query types using LLM.
Focuses on actionable insights without technical details.
"""

import subprocess
import json
import re
import sys
import os
from pathlib import Path
from typing import Dict, List, Any, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

class NarrativeGenerator:
    """Generates clean business narratives for all query types."""
    
    def __init__(self):
        self.client = None
        if OPENAI_AVAILABLE:
            api_key = os.getenv('OPENAI_API_KEY')
            if api_key:
                self.client = OpenAI(api_key=api_key)
    
    def generate_narrative(self, query: str, analysis_data: Dict[str, Any], query_type: str) -> str:
        """Generate clean business narrative based on query type and analysis data."""
        
        # Check if this is a future date analysis
        is_future_analysis = self._is_future_analysis(analysis_data)
        
        # Always try LLM first for clean, business-focused output
        if self.client:
            try:
                return self._generate_llm_narrative(query, analysis_data, query_type, is_future_analysis)
            except Exception as e:
                return self._generate_clean_fallback(query, analysis_data, query_type, is_future_analysis)
        else:
            return self._generate_clean_fallback(query, analysis_data, query_type, is_future_analysis)
    
    def _is_future_analysis(self, analysis_data: Dict[str, Any]) -> bool:
        """Check if the analysis is for a future date"""
        from datetime import datetime
        
        # Check if target_date is in the data
        target_date = analysis_data.get('analysis_date')
        if target_date:
            try:
                target_dt = datetime.strptime(target_date, "%Y-%m-%d")
                current_dt = datetime.now()
                return target_dt > current_dt
            except:
                pass
        
        # Check if any node has a future target_date
        target_node = analysis_data.get('target_node', {})
        if target_node and 'properties' in target_node:
            target_date = target_node['properties'].get('target_date')
            if target_date:
                try:
                    target_dt = datetime.strptime(target_date, "%Y-%m-%d")
                    current_dt = datetime.now()
                    return target_dt > current_dt
                except:
                    pass
        
        return False
    
    def _generate_llm_narrative(self, query: str, analysis_data: Dict[str, Any], query_type: str, is_future_analysis: bool = False) -> str:
        """Generate clean business narrative using LLM."""
        
        try:
            # Extract relevant data
            data_summary = self._extract_business_data(analysis_data, query_type)
            
            # Adjust tense based on whether it's future analysis
            tense_instruction = ""
            if is_future_analysis:
                tense_instruction = "IMPORTANT: This is a future prediction/forecast. Use future tense (will, would, is expected to, is predicted to) throughout your response."
            else:
                tense_instruction = "IMPORTANT: This is historical/current analysis. Use present or past tense as appropriate."
            
            # Create clean, business-focused prompt
            prompt = f"""
You are a senior business consultant providing clear, actionable insights to a business leader.

Business Question: {query}

Relevant Data: {data_summary}

{tense_instruction}

Please provide a concise, business-focused response that:
1. Directly answers their question using the specific data provided
2. Explains why it matters to their business
3. Suggests specific actions they can take

Keep it conversational, actionable, and free of technical jargon. Focus on business impact and next steps.
IMPORTANT: Use the exact numerical values from the Relevant Data section in your response.
"""
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a senior business consultant. Provide clear, actionable business insights without technical details. Always use the specific numerical data provided in your response."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return self._generate_clean_fallback(query, analysis_data, query_type)
    
    def _extract_business_data(self, analysis_data: Dict[str, Any], query_type: str) -> str:
        """Extract relevant business data for LLM prompt."""
        
        if query_type == 'ROOT_CAUSE':
            # Extract root cause data
            final_causes = analysis_data.get('final_root_causes', [])
            if final_causes:
                causes_summary = []
                for cause in final_causes[:3]:  # Top 3 most significant
                    # Handle both old and new structure
                    if 'info' in cause and 'properties' in cause['info']:
                        # Old structure
                        props = cause['info']['properties']
                    elif 'properties' in cause:
                        # New structure
                        props = cause['properties']
                    else:
                        continue
                        
                    kpi = props.get('kpi', 'metric')
                    value = props.get('value', 'location')
                    current = props.get('current_value', 0)
                    avg = props.get('historical_average', 0)
                    if avg != 0:
                        change = ((current - avg) / avg) * 100
                        causes_summary.append(f"{kpi} in {value}: {change:+.1f}% change")
                
                return f"Key findings: {', '.join(causes_summary)}" if causes_summary else "Analysis completed with significant findings"
            else:
                return "Analysis shows no significant root causes identified"
        
        elif query_type == 'INFO_RETRIEVAL':
            # Extract current value data
            target_node = analysis_data.get('target_node')
            if target_node and 'properties' in target_node:
                props = target_node['properties']
                current = props.get('current_value', 0)
                avg = props.get('historical_average', 0)
                return f"Current value: {current:.2f}, Historical average: {avg:.2f}"
            else:
                return "Data available for analysis"
        
        elif query_type == 'ANOMALY_CHECK':
            # Extract anomaly data
            target_node = analysis_data.get('target_node')
            if target_node and 'anomaly_stats' in target_node:
                is_anomalous = target_node['anomaly_stats'].get('is_anomalous', False)
                return f"Anomaly detected: {is_anomalous}"
            else:
                return "Anomaly analysis completed"
        
        else:
            return "Data analysis completed"
    
    def _generate_clean_fallback(self, query: str, analysis_data: Dict[str, Any], query_type: str, is_future_analysis: bool = False) -> str:
        """Generate clean fallback narrative without technical details."""
        
        if query_type == 'ROOT_CAUSE':
            return self._generate_root_cause_summary(query, analysis_data, is_future_analysis)
        elif query_type == 'INFO_RETRIEVAL':
            return self._generate_info_summary(query, analysis_data, is_future_analysis)
        elif query_type == 'ANOMALY_CHECK':
            return self._generate_anomaly_summary(query, analysis_data, is_future_analysis)
        else:
            return self._generate_general_summary(query, analysis_data, is_future_analysis)
    
    def _generate_root_cause_summary(self, query: str, analysis_data: Dict[str, Any], is_future_analysis: bool = False) -> str:
        """Generate clean root cause summary."""
        
        final_causes = analysis_data.get('final_root_causes', [])
        
        if not final_causes:
            if is_future_analysis:
                return f"Based on your question about '{query}', our predictive analysis shows no significant root causes that will require immediate attention. Your business is expected to perform within normal parameters."
            else:
                return f"Based on your question about '{query}', our analysis shows no significant root causes that require immediate attention. Your business appears to be performing within normal parameters."
        
        # Get top 3 most significant causes
        significant_causes = []
        for cause in final_causes[:3]:
            # Handle both old and new structure
            if 'info' in cause and 'properties' in cause['info']:
                # Old structure
                props = cause['info']['properties']
            elif 'properties' in cause:
                # New structure
                props = cause['properties']
            else:
                continue
                
            kpi = props.get('kpi', 'metric')
            value = props.get('value', 'location')
            current = props.get('current_value', 0)
            avg = props.get('historical_average', 0)
            
            if avg != 0:
                change = ((current - avg) / avg) * 100
                significant_causes.append(f"{kpi} in {value} ({change:+.1f}% change)")
        
        if significant_causes:
            if is_future_analysis:
                summary = f"Based on your question about '{query}', here's what our predictive analysis shows:\n\n"
                summary += f"The main factors that will affect your business are: {', '.join(significant_causes)}.\n\n"
                summary += "To prepare for these future challenges, I recommend focusing on the areas with the largest predicted changes first. These represent the most significant expected impacts on your business performance and should be your immediate priorities for action."
            else:
                summary = f"Based on your question about '{query}', here's what we found:\n\n"
                summary += f"The main factors affecting your business are: {', '.join(significant_causes)}.\n\n"
                summary += "To address these issues, I recommend focusing on the areas with the largest changes first. These represent the most significant impacts on your business performance and should be your immediate priorities for action."
        else:
            if is_future_analysis:
                summary = f"Based on your question about '{query}', our predictive analysis shows no significant root causes that will require immediate attention."
            else:
                summary = f"Based on your question about '{query}', our analysis shows no significant root causes that require immediate attention."
        
        return summary
    
    def _generate_info_summary(self, query: str, analysis_data: Dict[str, Any], is_future_analysis: bool = False) -> str:
        """Generate clean information summary."""
        
        target_node = analysis_data.get('target_node')
        if target_node and 'properties' in target_node:
            props = target_node['properties']
            current = props.get('current_value', 0)
            avg = props.get('historical_average', 0)
            
            if is_future_analysis:
                summary = f"Based on your question about '{query}', here's what our predictive analysis shows:\n\n"
                summary += f"Predicted value: {current:.2f}\n"
                summary += f"Historical average: {avg:.2f}\n\n"
                
                if avg != 0:
                    change = ((current - avg) / avg) * 100
                    summary += f"This represents a predicted {change:+.1f}% change from the historical average.\n\n"
                
                summary += "This predictive information helps you understand expected future performance and make informed decisions about your business strategy."
            else:
                summary = f"Based on your question about '{query}', here's what we found:\n\n"
                summary += f"Current value: {current:.2f}\n"
                summary += f"Historical average: {avg:.2f}\n\n"
                
                if avg != 0:
                    change = ((current - avg) / avg) * 100
                    summary += f"This represents a {change:+.1f}% change from the historical average.\n\n"
                
                summary += "This information helps you understand your current performance and make informed decisions about your business strategy."
        else:
            if is_future_analysis:
                summary = f"Based on your question about '{query}', we couldn't find specific predictive data in our current dataset. This might indicate that the future information you're looking for isn't available or needs to be collected from different sources."
            else:
                summary = f"Based on your question about '{query}', we couldn't find specific data in our current dataset. This might indicate that the information you're looking for isn't available or needs to be collected from different sources."
        
        return summary
    
    def _generate_anomaly_summary(self, query: str, analysis_data: Dict[str, Any], is_future_analysis: bool = False) -> str:
        """Generate clean anomaly summary."""
        
        target_node = analysis_data.get('target_node')
        if target_node and 'anomaly_stats' in target_node:
            is_anomalous = target_node['anomaly_stats'].get('is_anomalous', False)
            
            if is_future_analysis:
                summary = f"Based on your question about '{query}', here's what our predictive analysis shows:\n\n"
                
                if is_anomalous:
                    summary += "Yes, there is expected to be an anomaly in your future data. This indicates unusual patterns that might need your attention.\n\n"
                    summary += "I recommend preparing for these potential issues and taking proactive action to address any challenges or capitalize on opportunities."
                else:
                    summary += "No significant anomalies are predicted. Your business metrics are expected to perform within normal ranges.\n\n"
                    summary += "This is good news and suggests your current strategies will continue to work well."
            else:
                summary = f"Based on your question about '{query}', here's what we found:\n\n"
                
                if is_anomalous:
                    summary += "Yes, there is an anomaly detected in your data. This indicates unusual patterns that might need your attention.\n\n"
                    summary += "I recommend investigating the underlying causes and taking appropriate action to address any issues or capitalize on opportunities."
                else:
                    summary += "No significant anomalies were detected. Your business metrics appear to be performing within normal ranges.\n\n"
                    summary += "This is good news and suggests your current strategies are working well."
        else:
            if is_future_analysis:
                summary = f"Based on your question about '{query}', we couldn't complete the predictive anomaly analysis with the available data."
            else:
                summary = f"Based on your question about '{query}', we couldn't complete the anomaly analysis with the available data."
        
        return summary
    
    def _generate_general_summary(self, query: str, analysis_data: Dict[str, Any], is_future_analysis: bool = False) -> str:
        """Generate clean general summary."""
        
        if is_future_analysis:
            return f"Based on your question about '{query}', our predictive analysis has been completed. The data shows relevant insights about expected future performance that can help inform your business decisions. Consider reviewing the findings and taking appropriate action based on your business priorities."
        else:
            return f"Based on your question about '{query}', our analysis has been completed. The data shows relevant insights that can help inform your business decisions. Consider reviewing the findings and taking appropriate action based on your business priorities."

def main():
    """Test the narrative generator with sample data."""
    generator = NarrativeGenerator()
    
    # Test with sample data
    sample_data = {
        'target_node': {
            'properties': {
                'kpi': 'total_revenue',
                'value': 'Germany',
                'current_value': 50000,
                'historical_average': 45000
            },
            'anomaly_stats': {
                'is_anomalous': True
            }
        },
        'final_root_causes': [
            {
                'info': {
                    'properties': {
                        'kpi': 'num_customers',
                        'value': 'Germany',
                        'current_value': 1000,
                        'historical_average': 1200
                    }
                }
            }
        ]
    }
    
    # Test different query types
    queries = [
        ("Why revenue of Germany is decreasing?", sample_data, 'ROOT_CAUSE'),
        ("What is the current revenue of Germany?", sample_data, 'INFO_RETRIEVAL'),
        ("Is revenue of Germany anomalous?", sample_data, 'ANOMALY_CHECK')
    ]
    
    for query, data, query_type in queries:
        print(f"\n{'='*60}")
        print(f"Query: {query}")
        print(f"Type: {query_type}")
        print(f"{'='*60}")
        narrative = generator.generate_narrative(query, data, query_type)
        print(narrative)

if __name__ == "__main__":
    main()
