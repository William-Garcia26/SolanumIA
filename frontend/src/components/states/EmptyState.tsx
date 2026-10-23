import type { ReactNode } from "react";

type EmptyStateProps = { title: string; message: string; action?: ReactNode };

export function EmptyState({ title, message, action }: EmptyStateProps) {
  return (
    <section className="state-panel" aria-labelledby="empty-title">
      <h2 id="empty-title">{title}</h2>
      <p>{message}</p>
      {action}
    </section>
  );
}
