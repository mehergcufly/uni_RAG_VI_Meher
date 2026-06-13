// src/components/StatusBar.jsx
// Top bar showing connection status and Pinecone vector count

export default function StatusBar({ online, vectorCount }) {
  return (
    <div className="flex items-center justify-between px-5 py-3
                    border-b border-white/[0.06] bg-white/[0.02]">
      {/* Left — branding */}
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-brand-400 to-brand-700
                        flex items-center justify-center text-xl shadow-lg
                        shadow-brand-600/30 animate-glow">
          🎓
        </div>
        <div>
          <h1 className="text-[15px] font-display font-bold text-white tracking-tight leading-none">
            University RAG Chatbot
          </h1>
          {/* <p className="text-[11px] text-white/30 font-mono mt-0.5 tracking-wide">
            Pinecone · Gemini · FastAPI · React
          </p> */}
        </div>
      </div>

      {/* Right — status indicators */}
      <div className="flex items-center gap-3">
        {vectorCount !== null && (
          <span className="hidden sm:flex items-center gap-1.5 text-[11px] font-mono
                           text-white/35 px-2.5 py-1 rounded-full
                           bg-white/[0.04] border border-white/[0.07]">
            <span className="w-1.5 h-1.5 rounded-full bg-violet-400"></span>
            {vectorCount.toLocaleString()} vectors
          </span>
        )}

        <span
          className={`flex items-center gap-1.5 text-[11px] font-mono px-2.5 py-1
                      rounded-full border transition-all duration-500
                      ${
                        online
                          ? "bg-emerald-500/10 border-emerald-500/25 text-emerald-400"
                          : "bg-rose-500/10 border-rose-500/25 text-rose-400"
                      }`}
        >
          <span
            className={`w-1.5 h-1.5 rounded-full ${
              online ? "bg-emerald-400" : "bg-rose-400"
            }`}
          />
          {online ? "Live" : "Offline"}
        </span>
      </div>
    </div>
  );
}
