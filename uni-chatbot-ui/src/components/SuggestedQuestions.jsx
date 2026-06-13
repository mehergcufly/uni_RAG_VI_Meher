// src/components/SuggestedQuestions.jsx
// Quick-start chips shown before the first user message

const QUESTIONS = [
  "What are the admission requirements?",
  "How much is the tuition fee?",
  "What courses are available?",
  "When does the semester start?",
  "Tell me about hostel facilities",
  "How do I apply for financial aid?",
];

export default function SuggestedQuestions({ onSelect }) {
  return (
    <div className="px-5 pb-4">
      <p className="text-xs text-white/25 font-mono uppercase tracking-widest mb-3">
        Suggested questions
      </p>
      <div className="flex flex-wrap gap-2">
        {QUESTIONS.map((q, i) => (
          <button
            key={i}
            onClick={() => onSelect(q)}
            className="text-xs px-3.5 py-2 rounded-full font-body
                       bg-white/[0.04] border border-white/10 text-white/55
                       hover:bg-brand-500/15 hover:border-brand-500/35 hover:text-brand-300
                       transition-all duration-200 hover:-translate-y-0.5 active:scale-95"
          >
            {q}
          </button>
        ))}
      </div>
    </div>
  );
}
