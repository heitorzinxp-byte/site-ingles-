import type { ButtonHTMLAttributes, ReactNode } from "react";

type Props = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant: "primary" | "secondary";
  children: ReactNode;
};

export function CartoonButton({ variant, children, className = "", type = "button", ...rest }: Props) {
  return (
    <button type={type} className={`cartoon-btn cartoon-btn--${variant} ${className}`.trim()} {...rest}>
      {children}
    </button>
  );
}
