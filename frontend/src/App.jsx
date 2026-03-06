import { useState, useRef, useEffect } from 'react'
import { MessageSquare, Layout, Database, Network, Activity, Send, Loader2, Globe, Search } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import { clsx } from 'clsx'
import { twMerge } from 'tailwind-merge'
import { sendQuery } from './services/api'
import GraphView from './components/GraphView'

const Sidebar = ({ activeTab, setActiveTab }) => (
  <aside className="w-64 border-r border-border h-screen p-4 flex flex-col gap-4 fixed left-0 top-0 bg-surface/50 backdrop-blur-md z-20">
    <div className="flex items-center gap-2 px-2 py-4">
      <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
        <Network className="w-5 h-5 text-white" />
      </div>
      <div className="flex flex-col">
        <h1 className="font-bold text-xl tracking-tight leading-none">AegisAI</h1>
        <span className="text-[10px] text-muted-foreground font-mono mt-1 opacity-60">VERIFY // REASON // PROTECT</span>
      </div>
    </div>

    <nav className="space-y-1">
      {[
        { id: 'chat', icon: MessageSquare, label: "Chat" },
        { id: 'kb', icon: Database, label: "Knowledge Base" },
        { id: 'graph', icon: Network, label: "Graph View" },
        { id: 'eval', icon: Activity, label: "Evaluations" },
      ].map((item) => (
        <button
          key={item.id}
          onClick={() => setActiveTab(item.id)}
          className={clsx(
            "w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors",
            activeTab === item.id ? 'bg-primary/10 text-primary' : 'text-muted hover:text-text hover:bg-white/5'
          )}
        >
          <item.icon className="w-4 h-4" />
          {item.label}
        </button>
      ))}
    </nav>
  </aside>
)

const ChatInterface = () => {
  const [messages, setMessages] = useState([
    { role: 'system', content: 'Design System initialized. Orchestrator ready.' },
    { role: 'assistant', content: 'Hello! I am AegisAI. I can help you retrieve knowledge, analyze graphs, and verify facts. How can I assist you today?' }
  ])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [isSearchEnabled, setIsSearchEnabled] = useState(false)
  const [thoughts, setThoughts] = useState([])
  const scrollRef = useRef(null)

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, thoughts])

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const userMsg = { role: 'user', content: input };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setIsLoading(true);

    const initialThoughts = [
      { step: 'Planning Execution', status: 'active', icon: Layout },
    ];
    setThoughts(initialThoughts);

    try {
      // Dynamic thought sequence
      let currentThoughts = [...initialThoughts];

      const addThought = (step, icon) => {
        currentThoughts = [...currentThoughts.map(t => ({ ...t, status: 'complete' })), { step, status: 'active', icon }];
        setThoughts(currentThoughts);
      }

      setTimeout(() => addThought('Retrieving Semantic Context', Database), 1000);
      setTimeout(() => addThought('Traversing Knowledge Graph', Network), 2500);

      if (isSearchEnabled) {
        setTimeout(() => addThought('Searching Web (DuckDuckGo)', Globe), 4000);
        setTimeout(() => addThought('Synthesizing & Verifying Results', Activity), 6000);
      } else {
        setTimeout(() => addThought('Synthesizing & Verifying Results', Activity), 4000);
      }

      // Pass isSearchEnabled to the backend query
      const response = await sendQuery(userMsg.content, isSearchEnabled);

      let content = "";
      if (response.contexts && response.contexts.length > 0) {
        const mainCtx = response.contexts.find(ctx => ctx.metadata?.source === 'orchestrator') || response.contexts[0];
        content = Array.isArray(mainCtx.content) ? mainCtx.content.join('\n') : mainCtx.content;
      } else {
        content = "I processed your request, but found no specific contexts.";
      }

      setMessages(prev => [...prev, { role: 'assistant', content: content }]);
    } catch (error) {
      setMessages(prev => [...prev, { role: 'assistant', content: `**Error:** Failed to connect to AegisAI Orchestrator. Is the backend running?` }]);
    } finally {
      setIsLoading(false);
      setThoughts([]); // Clear thoughts after processing
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  }

  return (
    <div className="flex-1 flex flex-col h-screen ml-64">
      <header className="h-16 border-b border-border flex items-center px-8 justify-between bg-surface/30 backdrop-blur-sm sticky top-0 z-10">
        <h2 className="font-medium text-muted">Orchestrator Agent // Session #8492</h2>
        <div className="flex items-center gap-4">
          <button
            onClick={() => setIsSearchEnabled(!isSearchEnabled)}
            className={clsx(
              "flex items-center gap-2 px-3 py-1.5 rounded-full text-[10px] font-bold transition-all border",
              isSearchEnabled ? "bg-primary/20 text-primary border-primary/50" : "bg-white/5 text-muted border-border"
            )}
          >
            <Globe size={12} className={isSearchEnabled ? "animate-spin-slow" : ""} />
            {isSearchEnabled ? "ONLINE SEARCH ON" : "LOCAL MODE ONLY"}
          </button>
          <div className="h-4 w-[1px] bg-border mx-2" />
          <div className="flex items-center gap-2">
            <span className={`w-2 h-2 rounded-full ${isLoading ? 'bg-yellow-500 animate-ping' : 'bg-secondary'} `} />
            <span className="text-xs font-mono text-secondary">
              {isLoading ? 'PROCESSING' : 'SYSTEM ONLINE'}
            </span>
          </div>
        </div>
      </header>

      <div className="flex-1 overflow-y-auto p-8 space-y-6" ref={scrollRef}>
        {messages.map((msg, i) => (
          <div key={i} className={clsx(
            "flex gap-4 max-w-4xl",
            msg.role === 'assistant' ? "mr-auto" : "ml-auto flex-row-reverse"
          )}>
            <div className={clsx(
              "w-8 h-8 rounded-lg flex items-center justify-center shrink-0",
              msg.role === 'assistant' ? "bg-primary/20 text-primary" : "bg-primary text-white"
            )}>
              {msg.role === 'assistant' ? <Network size={16} /> : <div className="text-xs font-bold">U</div>}
            </div>

            <div className={clsx(
              "p-4 rounded-2xl text-sm leading-relaxed shadow-sm w-full",
              msg.role === 'assistant' ? "bg-surface border border-border rounded-tl-none" : "bg-primary text-white rounded-tr-none"
            )}>
              <div className="whitespace-pre-wrap font-sans">{msg.content}</div>
            </div>
          </div>
        ))}

        <AnimatePresence>
          {isLoading && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              className="space-y-4"
            >
              {thoughts.map((thought, i) => (
                <div key={i} className="flex items-center gap-3 ml-12 animate-in fade-in slide-in-from-left-2 duration-500">
                  <div className={clsx(
                    "w-6 h-6 rounded-md flex items-center justify-center",
                    thought.status === 'active' ? "bg-primary/20 text-primary animate-pulse" : "bg-green-500/20 text-green-500"
                  )}>
                    <thought.icon size={12} />
                  </div>
                  <span className={clsx(
                    "text-xs font-medium",
                    thought.status === 'active' ? "text-primary" : "text-muted"
                  )}>
                    {thought.step}...
                  </span>
                </div>
              ))}
              <div className="flex gap-4 max-w-3xl mr-auto">
                <div className="w-8 h-8 rounded-lg bg-primary/20 text-primary flex items-center justify-center shrink-0">
                  <Network size={16} />
                </div>
                <div className="bg-surface border border-border rounded-2xl rounded-tl-none p-4 flex items-center gap-2">
                  <Loader2 className="w-4 h-4 animate-spin text-muted" />
                  <span className="text-xs text-muted">AegisAI is thinking...</span>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <div className="p-4 border-t border-border bg-background">
        <div className="max-w-4xl mx-auto relative flex items-center gap-4">
          <div className="relative flex-1">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={isSearchEnabled ? "Ask a question (Web Search Enabled)..." : "Ask a question (Local Documents Only)..."}
              className="w-full bg-surface border border-border rounded-xl px-4 py-4 pr-12 focus:outline-none focus:border-primary transition-colors shadow-lg placeholder:text-muted/50"
              disabled={isLoading}
            />
            <button
              onClick={handleSend}
              disabled={isLoading || !input.trim()}
              className="absolute right-3 top-3 p-1.5 bg-primary rounded-lg text-white hover:bg-primary/90 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <Send size={16} />
            </button>
          </div>
          <button
            onClick={() => setIsSearchEnabled(!isSearchEnabled)}
            className={clsx(
              "p-4 rounded-xl border transition-all flex items-center justify-center bg-surface hover:bg-white/5",
              isSearchEnabled ? "border-primary text-primary shadow-[0_0_15px_rgba(var(--primary),0.3)]" : "border-border text-muted"
            )}
            title={isSearchEnabled ? "Disable Web Search" : "Enable Web Search"}
          >
            <Search size={20} />
          </button>
        </div>
      </div>
    </div>
  )
}

function App() {
  const [activeTab, setActiveTab] = useState('chat')

  return (
    <div className="min-h-screen bg-background text-text font-sans flex text-wrap">
      <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />

      {activeTab === 'chat' && <ChatInterface />}
      {activeTab === 'graph' && (
        <div className="flex-1 ml-64 h-screen">
          <GraphView />
        </div>
      )}
      {activeTab === 'kb' && (
        <div className="flex-1 ml-64 flex items-center justify-center text-muted">
          Knowledge Base Management - Coming Soon
        </div>
      )}
      {activeTab === 'eval' && (
        <div className="flex-1 ml-64 flex items-center justify-center text-muted">
          Evaluation Metrics - Coming Soon
        </div>
      )}
    </div>
  )
}

export default App
