export function DeliveryCompletionRing({ completion }: { completion: number }) {
  return (
    <div
      className="delivery-hero-ring"
      style={{
        background: `conic-gradient(var(--theme-hero-ring, #9cebcb) ${completion}%, var(--theme-hero-track, #454e75) ${completion}%)`,
      }}
    >
      <div>
        <strong>{completion}%</strong>
        <span>complete</span>
      </div>
    </div>
  );
}
