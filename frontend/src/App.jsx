import React, { useState } from 'react';
import { LayoutDashboard, Upload, FileText, Settings, Rocket } from 'lucide-react';
import Dashboard from './components/Dashboard';
import UploadLeads from './components/UploadLeads';
import TemplateManager from './components/TemplateManager';
import { cn } from './lib/utils';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');

  const tabs = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'upload', label: 'Upload Leads', icon: Upload },
    { id: 'templates', label: 'Templates', icon: FileText },
  ];

  return (
    <div className="min-h-screen bg-background text-text flex">
      {/* Sidebar */}
      <div className="w-64 bg-surface/30 border-r border-white/5 p-6 flex flex-col backdrop-blur-sm fixed h-full">
        <div className="flex items-center gap-3 mb-10 px-2">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary to-accent flex items-center justify-center shadow-lg shadow-primary/20">
            <Rocket className="w-5 h-5 text-white" />
          </div>
          <span className="font-bold text-xl tracking-tight">BulkMail</span>
        </div>

        <nav className="space-y-2 flex-1">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={cn(
                  "w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 group text-sm font-medium",
                  activeTab === tab.id
                    ? "bg-primary text-white shadow-lg shadow-primary/25"
                    : "text-text-muted hover:text-white hover:bg-white/5"
                )}
              >
                <Icon className={cn("w-5 h-5 transition-transform group-hover:scale-110", activeTab === tab.id ? "text-white" : "text-text-muted group-hover:text-white")} />
                {tab.label}
              </button>
            );
          })}
        </nav>

        <div className="text-xs text-text-muted px-4 py-2 opacity-50">
          v1.0.0
        </div>
      </div>

      {/* Main Content */}
      <main className="flex-1 ml-64 p-8 overflow-y-auto h-screen">
        <header className="mb-8">
          <h1 className="text-3xl font-bold bg-gradient-to-r from-white to-white/60 bg-clip-text text-transparent">
            {tabs.find(t => t.id === activeTab)?.label}
          </h1>
          <p className="text-text-muted mt-1">Manage your email outreach campaigns</p>
        </header>

        <div className="max-w-6xl animate-fade-in-up">
          {activeTab === 'dashboard' && <Dashboard />}
          {activeTab === 'upload' && <UploadLeads />}
          {activeTab === 'templates' && <TemplateManager />}
        </div>
      </main>
    </div>
  );
}

export default App;
