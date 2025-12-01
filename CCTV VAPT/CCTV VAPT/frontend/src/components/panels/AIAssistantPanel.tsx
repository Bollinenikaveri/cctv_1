import { useState, useEffect, useRef } from 'react';
import { useMutation } from '@tanstack/react-query';
import { askAssistant } from '../../services/api';

interface Source {
  device_id?: string;
  ip_address?: string;
  vendor?: string;
  vuln_count?: number;
  [key: string]: any;
}

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  sources?: Source[];
}

interface AIAssistantPanelProps {
  deviceId?: string;
  deviceName?: string;
  onClose?: () => void;
}

export default function AIAssistantPanel({ deviceId, deviceName, onClose }: AIAssistantPanelProps) {
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState<Message[]>([
    {
      role: 'assistant',
      content: deviceId
        ? `Hello! I'm **SankalpAI**, your security assistant. I have context for **${deviceName || 'this device'}**. Ask me about its vulnerabilities, risks, or how to secure it.`
        : "Hello! I'm **SankalpAI**, your AI security assistant with RAG-powered insights. Ask me anything about CCTV security, vulnerabilities, or how to secure your network.",
      timestamp: new Date(),
    }
  ]);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const chatMutation = useMutation({
    mutationFn: askAssistant,
    onSuccess: (data) => {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: data.response,
        timestamp: new Date(),
        sources: data.sources || []
      }]);
    },
    onError: () => {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: "Sorry, I encountered an error. Please check your connection or try again.",
        timestamp: new Date()
      }]);
    }
  });

  const handleSend = () => {
    if (!input.trim()) return;

    const userMsg = input.trim();
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMsg, timestamp: new Date() }]);

    chatMutation.mutate({
      message: userMsg,
      deviceId: deviceId
    });
  };

  return (
    <div className="flex flex-col h-full bg-gray-800 rounded-lg border border-gray-700 shadow-xl overflow-hidden">
      {/* Header */}
      <div className="bg-gray-900 p-4 border-b border-gray-700 flex justify-between items-center">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-to-br from-blue-600 to-cyan-500 rounded-full flex items-center justify-center p-1">
            <img src="/ai-chatbot-icon.svg?v=3" alt="AI" className="w-full h-full" />
          </div>
          <div>
            <h3 className="font-bold text-white">SankalpAI Assistant</h3>
            {deviceName && <p className="text-xs text-blue-400">Context: {deviceName}</p>}
            <p className="text-[10px] text-gray-500">RAG-Powered Security Insights</p>
          </div>
        </div>
        {onClose && (
          <button onClick={onClose} className="text-gray-400 hover:text-white">
            ✕
          </button>
        )}
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[85%] rounded-lg p-3 ${msg.role === 'user'
                ? 'bg-blue-600 text-white'
                : 'bg-gray-700 text-gray-200'
                }`}
            >
              <div className="whitespace-pre-wrap text-sm" dangerouslySetInnerHTML={{ __html: msg.content.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>') }}></div>

              {/* Source Citations */}
              {msg.sources && msg.sources.length > 0 && (
                <div className="mt-3 pt-3 border-t border-gray-600">
                  <p className="text-xs text-gray-400 mb-2">📚 Sources ({msg.sources.length}):</p>
                  <div className="space-y-1">
                    {msg.sources.slice(0, 3).map((source, sidx) => (
                      <div key={sidx} className="text-[10px] bg-gray-800 rounded px-2 py-1">
                        <span className="text-blue-400">
                          {source.device_id || source.ip_address || `Source ${sidx + 1}`}
                        </span>
                        {source.vendor && <span className="text-gray-500"> | {source.vendor}</span>}
                        {source.vuln_count !== undefined && (
                          <span className="text-orange-400"> | {source.vuln_count} vulns</span>
                        )}
                      </div>
                    ))}
                    {msg.sources.length > 3 && (
                      <p className="text-[10px] text-gray-500">+ {msg.sources.length - 3} more sources</p>
                    )}
                  </div>
                </div>
              )}

              <div className="text-[10px] opacity-50 mt-2 text-right">
                {msg.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
              </div>
            </div>
          </div>
        ))}
        {chatMutation.isPending && (
          <div className="flex justify-start">
            <div className="bg-gray-700 rounded-lg p-3 text-gray-400 text-sm animate-pulse">
              🔍 Searching knowledge base...
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="p-4 bg-gray-900 border-t border-gray-700">
        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSend()}
            placeholder="Ask about vulnerabilities, mitigation..."
            className="flex-1 bg-gray-800 border border-gray-600 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-blue-500"
            disabled={chatMutation.isPending}
          />
          <button
            onClick={handleSend}
            disabled={chatMutation.isPending || !input.trim()}
            className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 text-white px-4 py-2 rounded-lg transition"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
