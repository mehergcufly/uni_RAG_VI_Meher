// src/components/MessageBubble.jsx
// Renders a single chat message — user or bot

export default function MessageBubble({ msg }) {
  const isUser = msg.role === "user";

  return (
    <div
      className={`flex flex-col mb-5 animate-fadeUp ${
        isUser ? "items-end" : "items-start"
      }`}
    >
      {/* Bot label */}
      {!isUser && (
        <div className="flex items-center gap-2 mb-1.5">
          <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-brand-500 to-brand-700
                          flex items-center justify-center text-sm font-bold text-white
                          font-display shadow-lg shadow-brand-500/30">
            U
          </div>
          <span className="text-xs text-white/35 font-mono tracking-widest uppercase">
            UniBot
          </span>
        </div>
      )}

      {/* Bubble */}
      <div
        className={`max-w-[78%] px-4 py-3 rounded-2xl text-sm leading-relaxed font-body
          ${
            isUser
              ? "bg-gradient-to-br from-brand-500 to-brand-700 text-white rounded-br-sm shadow-lg shadow-brand-600/30"
              : "bg-white/[0.06] text-white/90 rounded-bl-sm border border-white/[0.08]"
          }`}
        style={{ whiteSpace: "pre-wrap", wordBreak: "break-word" }}
      >
        {msg.text}
      </div>

      {/* Source tags */}
      {msg.sources && msg.sources.length > 0 && (
        <div className="mt-2 flex flex-wrap gap-1.5">
          {msg.sources.map((src, i) => (
            <span
              key={i}
              className="text-[11px] px-2.5 py-1 rounded-full font-mono
                         bg-brand-500/10 text-brand-300 border border-brand-500/20
                         tracking-wide"
            >
              📄 {src}
            </span>
          ))}
        </div>
      )}

      {/* No context warning */}
      {!isUser && msg.context_found === false && (
        <p className="mt-1.5 text-[11px] text-amber-400/60 font-mono">
          ⚠ No matching documents found
        </p>
      )}
    </div>
  );
}
