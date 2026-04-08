"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Bot, Mail, Lock, Loader2, Zap } from "lucide-react";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleLogin(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");
    // TODO: integrar Supabase Auth
    setTimeout(() => {
      setLoading(false);
      window.location.href = "/dashboard";
    }, 1500);
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-dots relative overflow-hidden">
      {/* Orbs de fundo */}
      <div
        className="absolute top-[-20%] left-[-10%] w-[600px] h-[600px] rounded-full opacity-20 blur-[120px] pointer-events-none"
        style={{ background: "radial-gradient(circle, #6366f1, transparent)" }}
      />
      <div
        className="absolute bottom-[-20%] right-[-10%] w-[500px] h-[500px] rounded-full opacity-15 blur-[100px] pointer-events-none"
        style={{ background: "radial-gradient(circle, #8b5cf6, transparent)" }}
      />

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="glass w-full max-w-md p-8 relative"
        style={{ boxShadow: "0 8px 60px rgba(99,102,241,0.15)" }}
      >
        {/* Logo */}
        <div className="flex items-center gap-3 mb-8">
          <div
            className="w-12 h-12 rounded-xl flex items-center justify-center"
            style={{ background: "var(--gradient-primary)" }}
          >
            <Bot size={24} color="white" />
          </div>
          <div>
            <h1 className="text-xl font-bold gradient-text">ContaFlow</h1>
            <p className="text-xs" style={{ color: "var(--text-muted)" }}>
              Orquestração RPA Contábil
            </p>
          </div>
        </div>

        <div className="gradient-line mb-6" />

        <h2 className="text-2xl font-bold mb-1" style={{ color: "var(--text-primary)" }}>
          Bem-vindo de volta
        </h2>
        <p className="text-sm mb-6" style={{ color: "var(--text-secondary)" }}>
          Acesse sua plataforma de robôs contábeis
        </p>

        <form onSubmit={handleLogin} className="flex flex-col gap-4">
          {/* Email */}
          <div className="relative">
            <Mail
              size={16}
              className="absolute left-3 top-1/2 -translate-y-1/2"
              style={{ color: "var(--text-muted)" }}
            />
            <input
              type="email"
              placeholder="seu@email.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              className="w-full pl-10 pr-4 py-3 rounded-xl text-sm outline-none transition-all"
              style={{
                background: "rgba(255,255,255,0.05)",
                border: "1px solid var(--border-glass)",
                color: "var(--text-primary)",
              }}
              onFocus={(e) =>
                (e.target.style.borderColor = "rgba(99,102,241,0.5)")
              }
              onBlur={(e) =>
                (e.target.style.borderColor = "var(--border-glass)")
              }
            />
          </div>

          {/* Senha */}
          <div className="relative">
            <Lock
              size={16}
              className="absolute left-3 top-1/2 -translate-y-1/2"
              style={{ color: "var(--text-muted)" }}
            />
            <input
              type="password"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              className="w-full pl-10 pr-4 py-3 rounded-xl text-sm outline-none transition-all"
              style={{
                background: "rgba(255,255,255,0.05)",
                border: "1px solid var(--border-glass)",
                color: "var(--text-primary)",
              }}
              onFocus={(e) =>
                (e.target.style.borderColor = "rgba(99,102,241,0.5)")
              }
              onBlur={(e) =>
                (e.target.style.borderColor = "var(--border-glass)")
              }
            />
          </div>

          {error && (
            <p className="text-sm text-center" style={{ color: "#ef4444" }}>
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={loading}
            className="btn-primary flex items-center justify-center gap-2 py-3 mt-2"
          >
            {loading ? (
              <Loader2 size={18} className="animate-spin" />
            ) : (
              <Zap size={18} />
            )}
            {loading ? "Entrando..." : "Entrar na plataforma"}
          </button>
        </form>

        <p className="text-center text-xs mt-6" style={{ color: "var(--text-muted)" }}>
          ContaFlow v0.1 · Escritório contábil inteligente
        </p>
      </motion.div>
    </div>
  );
}
