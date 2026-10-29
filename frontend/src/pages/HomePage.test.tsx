import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";

import { HomePage } from "./HomePage";

describe("HomePage", () => {
  it("preserves the Lovable content and non-diagnostic warning", () => {
    render(<MemoryRouter><HomePage /></MemoryRouter>);

    expect(screen.getByRole("heading", { name: /cuide su tomate con una foto/i })).toBeInTheDocument();
    expect(screen.getByText(/no son un diagnóstico definitivo/i)).toBeInTheDocument();
    expect(screen.getByRole("img", { name: /hoja de tomate en el campo/i })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /analizar una hoja/i })).toHaveAttribute("href", "/analizar");
  });
});
