import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Lets the two e2e dev servers build into separate folders instead of corrupting one.
  distDir: process.env.NEXT_DIST_DIR || ".next",
};

export default nextConfig;
