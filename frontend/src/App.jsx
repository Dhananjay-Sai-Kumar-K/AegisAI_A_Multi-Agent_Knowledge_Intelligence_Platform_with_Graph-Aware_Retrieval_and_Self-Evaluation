import { useState, useRef, useEffect } from 'react'
import { MessageSquare, Layout, Database, Network, Activity, Send, Loader2 } from 'lucide-react'
import { clsx } from 'clsx'
import { twMerge } from 'tailwind-merge'
import { sendQuery } from './services/api'
// import ReactMarkdown from 'react-markdown'

// Placeholder components
const Sidebar = () => (
  <aside className="w-64 border-r border-border h-screen p-4 flex flex-col gap-4 fixed left-0 top-0 bg-surface/50 backdrop-blur-md">
    <div className="flex items-center gap-2 px-2 py-4">
      <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
        <Network className="w-5 h-5 text-white" />
      </div>
      <h1 className="font-bold text-xl tracking-tight">AegisAI</h1>
    </div>

    <nav className="space-y-1">
      {[
        { icon: MessageSquare, label: "Chat" },
        { icon: Database, label: "Knowledge Base" },
        { icon: Network, label: "Graph View" },
        { icon: Activity, label: "Evaluations" },
      ].map((item, i) => (
        <button key={i} className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${i === 0 ? 'bg-primary/10 text-primary' : 'text-muted hover:text-text hover:bg-white/5'}`}>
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
  const scrollRef = useRef(null)

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages])

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const userMsg = { role: 'user', content: input };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await sendQuery(userMsg.content);

      let content = "";
      if (response.contexts && response.contexts.length > 0) {
        content = "Here is what I found:\n\n";
        response.contexts.forEach(ctx => {
          content += `**Source (${ctx.type}):**\n`;
          if (Array.isArray(ctx.content)) {
            ctx.content.forEach(c => content += `- ${c}\n`);
          } else {
            content += JSON.stringify(ctx.content, null, 2);
          }
          content += "\n";
        });
      } else {
        content = "I processed your request, but found no specific contexts.";
      }

      setMessages(prev => [...prev, { role: 'assistant', content: content }]);
    } catch (error) {
      setMessages(prev => [...prev, { role: 'assistant', content: `**Error:** Failed to connect to AegisAI Orchestrator. Is the backend running?` }]);
    } finally {
      setIsLoading(false);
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
        <div className="flex items-center gap-2">
          <span className={`w-2 h-2 rounded-full ${isLoading ? 'bg-yellow-500 animate-ping' : 'bg-secondary'} `} />
          <span className="text-xs font-mono text-secondary">
            {isLoading ? 'PROCESSING' : 'SYSTEM ONLINE'}
          </span>
        </div>
      </header>

      <div className="flex-1 overflow-y-auto p-8 space-y-6" ref={scrollRef}>
        {messages.map((msg, i) => (
          <div key={i} className={clsx(
            "flex gap-4 max-w-3xl",
            msg.role === 'assistant' ? "mr-auto" : "ml-auto flex-row-reverse"
          )}>
            <div className={clsx(
              "w-8 h-8 rounded-lg flex items-center justify-center shrink-0",
              msg.role === 'assistant' ? "bg-primary/20 text-primary" : "bg-primary text-white"
            )}>
              {msg.role === 'assistant' ? <Network size={16} /> : <div className="text-xs font-bold">U</div>}
            </div>

            <div className={clsx(
              "p-4 rounded-2xl text-sm leading-relaxed shadow-sm",
              msg.role === 'assistant' ? "bg-surface border border-border rounded-tl-none" : "bg-primary text-white rounded-tr-none"
            )}>
              <div className="whitespace-pre-wrap">{msg.content}</div>
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="flex gap-4 max-w-3xl mr-auto">
            <div className="w-8 h-8 rounded-lg bg-primary/20 text-primary flex items-center justify-center shrink-0">
              <Network size={16} />
            </div>
            <div className="bg-surface border border-border rounded-2xl rounded-tl-none p-4 flex items-center gap-2">
              <Loader2 className="w-4 h-4 animate-spin text-muted" />
              <span className="text-xs text-muted">Thinking...</span>
            </div>
          </div>
        )}
      </div>

      <div className="p-4 border-t border-border bg-background">
        <div className="max-w-3xl mx-auto relative">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask a question to the multi-agent system..."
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
      </div>
    </div>
  )
}

function App() {
  return (
    <div className="min-h-screen bg-background text-text font-sans">
      <Sidebar />
      <ChatInterface />
    </div>
  )
}

export default App
