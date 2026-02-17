import { initAuth } from "better-auth";
import { nextJsClient } from "better-auth/next-js";

export const auth = initAuth({
  secret: process.env.AUTH_SECRET || "fallback_secret_for_dev",
  database: {
    provider: "postgresql",
    url: process.env.DATABASE_URL || "",
  },
});

export const { getServerSession } = nextJsClient(auth);