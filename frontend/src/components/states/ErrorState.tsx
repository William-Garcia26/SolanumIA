type ErrorStateProps = { title?: string; message: string; onRetry?: () => void };

export function ErrorState({ title = "No fue posible completar la accion", message, onRetry }: ErrorStateProps) {
  return (
    <section className="state-panel state-panel--error" aria-labelledby="error-title" role="alert">
      <h2 id="error-title">{title}</h2>
      <p>{message}</p>
      {onRetry ? <button type="button" className="button button--outline" onClick={onRetry}>Intentar de nuevo</button> : null}
    </section>
  );
}
