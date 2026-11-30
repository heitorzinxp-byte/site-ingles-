import { render, screen } from "@testing-library/react";
import { CartoonButton } from "./CartoonButton";

it("renders a 44px+ tappable button with the cartoon class", () => {
  render(<CartoonButton variant="primary">Bora!</CartoonButton>);
  const b = screen.getByRole("button", { name: "Bora!" });
  expect(b).toHaveClass("cartoon-btn", "cartoon-btn--primary");
});
