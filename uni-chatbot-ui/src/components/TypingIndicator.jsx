// src/components/TypingIndicator.jsx
// Animated three-dot "thinking" indicator shown while waiting for Gemini

export default function TypingIndicator() {
  return (
    <div className="flex items-center gap-1.5 px-4 py-3 rounded-2xl rounded-bl-sm
                    bg-white/5 border border-white/8 w-fit animate-fadeUp">
      {[0, 1, 2].map((i) => (
        <span
          key={i}
          className="block w-2 h-2 rounded-full bg-brand-400 animate-bounce3"
          style={{ animationDelay: `${i * 0.15}s` }}
        />
      ))}
    </div>
  );
}
