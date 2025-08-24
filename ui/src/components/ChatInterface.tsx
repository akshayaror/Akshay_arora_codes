import React, { useState, useRef, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Send, Bot, User, AlertCircle } from 'lucide-react';

interface Message {
  id: string;
  type: 'user' | 'bot' | 'error';
  content: string;
  timestamp: Date;
  queryInfo?: any;
  results?: any;
}

interface ChatInterfaceProps {
  onQuerySubmit: (query: string) => void;
}

const API_BASE_URL = 'http://localhost:5000/api';

export function ChatInterface({ onQuerySubmit }: ChatInterfaceProps) {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      type: 'bot',
      content: 'Hello! I\'m your Anomaly Analyzer Assistant. Ask me anything about revenue, customers, orders, or any business metrics. I\'ll analyze the data and show you root causes, anomalies, and insights.',
      timestamp: new Date()
    }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const scrollAreaRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollAreaRef.current) {
      scrollAreaRef.current.scrollTop = scrollAreaRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: input.trim(),
      timestamp: new Date()
    };

    console.log('Adding user message:', userMessage);
    setMessages(prev => {
      const newMessages = [...prev, userMessage];
      console.log('Updated messages after user:', newMessages);
      return newMessages;
    });
    setIsLoading(true);
    onQuerySubmit(input.trim());

    try {
      // Call our API
      const response = await fetch(`${API_BASE_URL}/query`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ query: input.trim() })
      });

      const data = await response.json();
      console.log('Chat response:', data);

      if (data.success) {
        // Format the response based on query type
        let content = '';
        
        if (data.query_info.query_type === 'ROOT_CAUSE') {
          if (!data.query_info.target_kpi || !data.query_info.target_value) {
            content = `❌ **Could not understand your query**\n\nPlease try asking something like:\n• "Why is revenue declining for Germany?"\n• "What caused the anomaly in customers for Berlin?"\n• "Why is AOV anomalous for Paris?"`;
          } else {
            const kpiDisplay = data.query_info.target_kpi === 'total_revenue' ? 'Revenue' : 
                             data.query_info.target_kpi === 'num_customers' ? 'Customer Count' :
                             data.query_info.target_kpi === 'num_orders' ? 'Order Count' :
                             data.query_info.target_kpi === 'arpu' ? 'Average Revenue Per User' :
                             data.query_info.target_kpi === 'aov' ? 'Average Order Value' : data.query_info.target_kpi;
            
            content = `🔍 **Root Cause Analysis: Why is ${kpiDisplay} declining in ${data.query_info.target_value}?**\n\n`;
            
            // Check if there's an error in the results
            if (data.results.error) {
              content += `❌ ${data.results.error}`;
            } else if (data.results.message) {
              content += `ℹ️ ${data.results.message}`;
            } else if (data.results.final_root_causes && data.results.final_root_causes.length > 0) {
              content += `🎯 **I found ${data.results.final_root_causes.length} root causes that are directly impacting your issue:**\n\n`;
              data.results.final_root_causes.slice(0, 5).forEach((cause: any, index: number) => {
                const kpi = cause.properties?.kpi || cause.kpi;
                const level = cause.properties?.level || cause.level;
                const value = cause.properties?.value || cause.value;
                const currentValue = cause.properties?.current_value || cause.current_value;
                const historicalAvg = cause.properties?.historical_average || cause.historical_average;
                
                // Convert KPI names to readable format
                const kpiDisplay = kpi === 'total_revenue' ? 'Revenue' : 
                                 kpi === 'num_customers' ? 'Customer Count' :
                                 kpi === 'num_orders' ? 'Order Count' :
                                 kpi === 'arpu' ? 'Average Revenue Per User' :
                                 kpi === 'aov' ? 'Average Order Value' : kpi;
                
                // Convert level to readable format
                const levelDisplay = level === 'country_level' ? 'Country' :
                                   level === 'state_level' ? 'State' :
                                   level === 'city_level' ? 'City' :
                                   level === 'category_level' ? 'Category' :
                                   level === 'product_level' ? 'Product' : level;
                
                // Calculate percentage change
                const percentageChange = historicalAvg > 0 ? 
                  ((currentValue - historicalAvg) / historicalAvg * 100).toFixed(1) : 0;
                const changeDirection = percentageChange > 0 ? 'increased' : 'decreased';
                
                content += `• **${kpiDisplay} in ${value} (${levelDisplay})**\n`;
                content += `  - Currently at ${currentValue.toLocaleString()} (${changeDirection} by ${Math.abs(percentageChange)}% from normal)\n`;
                content += `  - This is directly affecting your ${data.query_info.target_kpi === 'total_revenue' ? 'revenue' : 'performance'}\n\n`;
              });
              
              if (data.results.intermediate_root_causes && data.results.intermediate_root_causes.length > 0) {
                content += `📋 **Additionally, I found ${data.results.intermediate_root_causes.length} intermediate factors that may be contributing to the problem.**\n\n`;
              }
            } else {
              content += 'No significant root causes found.';
            }
          }
        } else if (data.query_info.query_type === 'INFO_RETRIEVAL') {
          if (!data.query_info.target_kpi || !data.query_info.target_value) {
            content = `❌ **Could not understand your query**\n\nPlease try asking something like:\n• "What is revenue of Germany?"\n• "Show me customers for Berlin"\n• "Get information about orders for Paris"`;
          } else {
            const kpiDisplay = data.query_info.target_kpi === 'total_revenue' ? 'Revenue' : 
                             data.query_info.target_kpi === 'num_customers' ? 'Customer Count' :
                             data.query_info.target_kpi === 'num_orders' ? 'Order Count' :
                             data.query_info.target_kpi === 'arpu' ? 'Average Revenue Per User' :
                             data.query_info.target_kpi === 'aov' ? 'Average Order Value' : data.query_info.target_kpi;
            
            content = `📊 **Here's what I found about ${kpiDisplay} in ${data.query_info.target_value}:**\n\n`;
            if (data.results.error) {
              content += `❌ ${data.results.error}`;
            } else if (data.results.properties) {
              
              const currentValue = data.results.properties.kpi_value || data.results.properties.current_value;
              const historicalAvg = data.results.properties.historical_average;
              
              content += `• **Current ${kpiDisplay}**: ${currentValue.toLocaleString()}\n`;
              if (historicalAvg) {
                const percentageChange = ((currentValue - historicalAvg) / historicalAvg * 100).toFixed(1);
                const changeDirection = percentageChange > 0 ? 'up' : 'down';
                content += `• **Historical Average**: ${historicalAvg.toLocaleString()}\n`;
                content += `• **Change**: ${changeDirection} by ${Math.abs(percentageChange)}%\n`;
              }
              
              if (data.results.anomaly_stats) {
                const anomalyStatus = data.results.anomaly_stats.is_anomalous ? '🚨 Unusual' : '✅ Normal';
                content += `• **Status**: ${anomalyStatus}\n`;
              }
            } else {
              content += 'Information retrieved successfully.';
            }
          }
        } else if (data.query_info.query_type === 'ANOMALY_CHECK') {
          if (!data.query_info.target_kpi || !data.query_info.target_value) {
            content = `❌ **Could not understand your query**\n\nPlease try asking something like:\n• "Is revenue anomalous for Germany?"\n• "Check if customers are anomalous for Berlin"\n• "Is AOV declining for Paris?"`;
          } else {
            const kpiDisplay = data.query_info.target_kpi === 'total_revenue' ? 'Revenue' : 
                             data.query_info.target_kpi === 'num_customers' ? 'Customer Count' :
                             data.query_info.target_kpi === 'num_orders' ? 'Order Count' :
                             data.query_info.target_kpi === 'arpu' ? 'Average Revenue Per User' :
                             data.query_info.target_kpi === 'aov' ? 'Average Order Value' : data.query_info.target_kpi;
            
            content = `⚠️ **Anomaly Analysis for ${kpiDisplay} in ${data.query_info.target_value}:**\n\n`;
            if (data.results.error) {
              content += `❌ ${data.results.error}`;
            } else {
              
              const anomalyStatus = data.results.is_anomalous ? '🚨 **Unusual behavior detected**' : '✅ **Normal performance**';
              content += `• **Status**: ${anomalyStatus}\n`;
              
              if (data.results.current_value !== undefined && data.results.baseline_value !== undefined) {
                const percentageChange = ((data.results.current_value - data.results.baseline_value) / data.results.baseline_value * 100).toFixed(1);
                const changeDirection = percentageChange > 0 ? 'above' : 'below';
                
                content += `• **Current ${kpiDisplay}**: ${data.results.current_value.toLocaleString()}\n`;
                content += `• **Expected Range**: ${data.results.baseline_value.toLocaleString()}\n`;
                content += `• **Deviation**: ${Math.abs(percentageChange)}% ${changeDirection} normal levels\n`;
              }
              
              if (data.results.anomaly_score !== undefined) {
                content += `• **Anomaly Score**: ${data.results.anomaly_score.toFixed(2)}\n`;
              }
            }
          }
        } else {
          content = 'Analysis completed successfully.';
        }

        const botMessage: Message = {
          id: (Date.now() + 1).toString(),
          type: 'bot',
          content,
          timestamp: new Date(),
          queryInfo: data.query_info,
          results: data.results
        };

        console.log('Adding bot message:', botMessage);
        setMessages(prev => {
          const newMessages = [...prev, botMessage];
          console.log('Updated messages:', newMessages);
          return newMessages;
        });
      } else {
        throw new Error(data.error || 'Unknown error');
      }
    } catch (error) {
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'error',
        content: `❌ Error: ${error instanceof Error ? error.message : 'Failed to process query'}`,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
      setInput('');
    }
  };

  return (
    <div className="chat-container h-full">
      <div className="flex items-center gap-3 p-4 border-b border-border">
        <Bot className="w-6 h-6 text-primary" />
        <div>
          <h2 className="font-semibold text-lg">Anomaly Analyzer Assistant</h2>
          <p className="text-sm text-muted-foreground">Ask questions about your business metrics</p>
        </div>
      </div>

      <ScrollArea className="flex-1 p-4" ref={scrollAreaRef}>
        <div className="space-y-4">
          {messages.map((message) => (
            <div
              key={message.id}
              className={`flex items-start gap-3 ${
                message.type === 'user' ? 'justify-end' : 'justify-start'
              }`}
            >
              {(message.type === 'bot' || message.type === 'error') && (
                <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
                  message.type === 'error' ? 'bg-red-100' : 'bg-primary/20'
                }`}>
                  {message.type === 'error' ? (
                    <AlertCircle className="w-4 h-4 text-red-600" />
                  ) : (
                    <Bot className="w-4 h-4 text-primary" />
                  )}
                </div>
              )}
              
              <div
                className={`max-w-[80%] rounded-lg p-3 ${
                  message.type === 'user' 
                    ? 'message-user' 
                    : message.type === 'error'
                    ? 'bg-red-50 border border-red-200'
                    : 'message-bot'
                }`}
              >
                <div className="text-sm message-content whitespace-pre-line">{message.content}</div>
                <p className="text-xs opacity-70 mt-2">
                  {message.timestamp.toLocaleTimeString([], { 
                    hour: '2-digit', 
                    minute: '2-digit' 
                  })}
                </p>
              </div>

              {message.type === 'user' && (
                <div className="w-8 h-8 bg-secondary rounded-full flex items-center justify-center flex-shrink-0">
                  <User className="w-4 h-4 text-secondary-foreground" />
                </div>
              )}
            </div>
          ))}
          
          {isLoading && (
            <div className="flex items-start gap-3">
              <div className="w-8 h-8 bg-primary/20 rounded-full flex items-center justify-center">
                <Bot className="w-4 h-4 text-primary animate-pulse" />
              </div>
              <div className="message-bot rounded-lg p-3">
                <div className="flex gap-1">
                  <div className="w-2 h-2 bg-primary/60 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                  <div className="w-2 h-2 bg-primary/60 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                  <div className="w-2 h-2 bg-primary/60 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
              </div>
            </div>
          )}
        </div>
      </ScrollArea>

      <form onSubmit={handleSubmit} className="p-4 border-t border-border">
        <div className="flex gap-2">
          <Input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about revenue, customers, orders, or any business metrics..."
            disabled={isLoading}
            className="flex-1"
          />
          <Button 
            type="submit" 
            disabled={!input.trim() || isLoading}
            className="px-3"
          >
            <Send className="w-4 h-4" />
          </Button>
        </div>
      </form>
    </div>
  );
}