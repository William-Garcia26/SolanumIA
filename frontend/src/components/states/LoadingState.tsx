type LoadingStateProps = { message?: string };

export function LoadingState({ message = "Cargando informacion..." }: LoadingStateProps) {
  return (
    <div className="state-panel" role="status" aria-live="polite">
      <span className="spinner" aria-hidden="true" />
      <p>{message}</p>
    </div>
  );
}
