import React, { useState } from 'react';
import { ChatInterface } from '@/components/ChatInterface';
import KnowledgeGraph from '@/components/KnowledgeGraph';

export default function KnowledgeGraphChatbot() {
  const [currentQuery, setCurrentQuery] = useState<string>('');

  const handleQuerySubmit = (query: string) => {
    setCurrentQuery(query);
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-border bg-card">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center gap-4">
            <div className="w-8 h-8 bg-gradient-to-br from-dt-magenta to-dt-magenta/70 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-sm">DT</span>
            </div>
            <div>
              <h1 className="text-xl font-bold text-foreground">Anomaly Analyzer</h1>
              <p className="text-sm text-muted-foreground">Business Intelligence & Root Cause Analysis Platform</p>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-6 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 h-[calc(100vh-140px)]">
          {/* Chat Interface */}
          <div className="flex flex-col">
            <ChatInterface onQuerySubmit={handleQuerySubmit} />
          </div>

          {/* Knowledge Graph Visualization */}
          <div className="flex flex-col">
            <div className="mb-4">
              <h2 className="text-lg font-semibold text-foreground mb-2">Data Relationships</h2>
              <p className="text-sm text-muted-foreground">
                Visualize the relationships between business metrics, dimensions, and root causes
              </p>
            </div>
            <div className="flex-1">
              <KnowledgeGraph highlightedQuery={currentQuery} />
            </div>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-border bg-card/50 backdrop-blur-sm">
        <div className="container mx-auto px-6 py-4">
                      <div className="flex items-center justify-between text-sm text-muted-foreground">
              <p>© 2024 Anomaly Analyzer Platform. All rights reserved.</p>
              <div className="flex items-center gap-4">
                <span>Powered by Advanced Analytics & LLM Technology</span>
                <div className="w-2 h-2 bg-primary rounded-full animate-pulse"></div>
              </div>
            </div>
        </div>
      </footer>
    </div>
  );
}