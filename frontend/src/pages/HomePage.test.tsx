import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";

import { HomePage } from "./HomePage";

describe("HomePage", () => {
  it("explains that the system does not yet provide diagnoses", () => {
    render(<MemoryRouter><HomePage /></MemoryRouter>);

    expect(screen.getByRole("heading", { name: /lectura inicial/i })).toBeInTheDocument();
    expect(screen.getByText(/aun no analiza imagenes/i)).toBeInTheDocument();
  });
});
