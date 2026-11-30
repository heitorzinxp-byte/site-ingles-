import { render, screen } from "@testing-library/react";

vi.mock("./actions", () => ({ requestLoginLink: vi.fn() }));

import { LoginForm } from "./LoginForm";

it("explains a link opened in another browser", () => {
  render(<LoginForm erro="link" />);
  expect(screen.getByText(/mesmo navegador/)).toBeInTheDocument();
});

it("shows nothing extra on a normal visit", () => {
  render(<LoginForm />);
  expect(screen.queryByText(/mesmo navegador/)).toBeNull();
});
