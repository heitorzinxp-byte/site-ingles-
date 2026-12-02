import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Lets the two e2e dev servers build into separate folders instead of corrupting one.
  distDir: process.env.NEXT_DIST_DIR || ".next",
  // the dev badge covers the page in screenshots
  devIndicators: false,
  // the studio lists reference art dropped into public/reference-assets at request time
  outputFileTracingIncludes: { "/studio/**": ["./public/reference-assets/**/*"] },
};

export default nextConfig;
